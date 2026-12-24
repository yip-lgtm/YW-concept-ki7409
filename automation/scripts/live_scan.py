#!/usr/bin/env python3
"""12 Strategy Live Scanner — runs all 12 detectors every 15 min, 24/7.

Pipeline:
  1. Fetch latest bars (5m + 1h) for each ticker in parallel
  2. Run 12 detectors in parallel (no LLM, pure technical)
  3. If any detector signals → invoke LLM grader for confirmation
  4. If LLM grades A or B → fire signal:
     - Send TG alert
     - Publish to AI-Trader
     - Log to signals.jsonl
  5. Save state for supervisor monitor

Detectors (12):
  1. H-Pattern        (5m)
  2. 3-Pushes         (5m/15m)
  3. Two-Yang-One-Yin (15m)
  4. RSI-Divergence   (5m)
  5. 50-20-Pullback   (5m)
  6. Stair-Pattern    (5m)
  7. CRT              (5m + 4h)
  8. Kell-Cycle       (5m, 5 sub-detectors)
  9. OCS-BTC-5m       (5m, KNN)

Tickers (4):
  - MNQ=F (Micro Nasdaq) — primary
  - MES=F (Micro S&P)    — secondary
  - M2K=F (Micro Russell) — secondary
  - BTC-USD             — crypto

Cost optimization:
  - 9 detectors × 4 tickers × 288 runs/day = 10,368 detector calls/day (no LLM, ~5s)
  - LLM only on detector signal: ~10-30 calls/day
  - Total LLM cost: ~$0.05-0.10/day
"""
from __future__ import annotations
import os
try:  # the token may have been rotated; the file wins over the env
    from tg_token import TG_TOKEN
except ImportError:  # not running from the scripts directory
    TG_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
import sys
import json
import time
import traceback
import requests
import numpy as np
import pandas as pd
from datetime import datetime, timezone, timedelta
try:
    from zoneinfo import ZoneInfo
    NY_TZ = ZoneInfo("America/New_York")
except ImportError:
    NY_TZ = timezone(timedelta(hours=-5))  # EST fallback

# --- LLM health tracking ---------------------------------------------------
# 2026-12-10: the MiniMax Token Plan ran out mid-day. chat() then returned
# an error string instead of content, llm_grade() turned that into
# {"grade": "?", "confidence": 0}, and every candidate was dropped with
# "[skip] conf 0 < 40". The workflow still reported success because the
# exit code was swallowed by "python ... | tee log". A dead LLM therefore
# looked exactly like a quiet market: zero signals, green CI, no clue.
#
# These counters let the scan tell the two apart. Every grading call is
# counted; llm_health_gate() turns the job red when *all* of them failed.
LLM_CALL_STATS = {"attempts": 0, "success": 0, "failures": 0, "errors": []}


def _llm_fail(reason: str) -> None:
    """Record one failed LLM grading call, keeping the real error text."""
    LLM_CALL_STATS["failures"] += 1
    err = " ".join(str(reason).split())
    if err and err not in LLM_CALL_STATS["errors"]:
        LLM_CALL_STATS["errors"].append(err[:400])


_LLM_FAILURE_PREFIXES = ("llm:", "err:", "no parse")


def _grading_failed(grade_data: dict) -> bool:
    """True when llm_grade() could not produce a verdict at all.

    A grade of "?" is not automatically a failure: the model really does
    answer "?" for setups it judges to be noise, and that is a decision,
    not an outage. Only the three paths where llm_grade never got a
    usable answer count - a transport/API error, an exception, or a
    reply that would not parse. Those are the ones worth retrying once
    the grader is healthy again.
    """
    if grade_data.get("grade") != "?":
        return False
    return str(grade_data.get("reason") or "").startswith(_LLM_FAILURE_PREFIXES)


GRADER_NOTICE_COOLDOWN_SEC = 6 * 3600


def _grader_notice_path() -> Path:
    """Where the notice marker lives. Resolved lazily: REPO is defined
    further down this module."""
    return REPO / "automation" / "reports" / "live_scan" / "grader_notice.json"


def _clear_grader_notice() -> None:
    """Forget that the grader was reported down, so the next outage tells
    the user again."""
    try:
        notice = _grader_notice_path()
        if notice.exists():
            notice.unlink()
    except Exception:
        pass


def _notify_grader_down(err: str) -> None:
    """Tell the user once that the grader is dead.

    A red CI job is not a notification. The user was watching the Telegram
    channel for signals and found silence; the reason - an exhausted
    five-hour Token Plan window - was only ever in the job log. The window
    resets on its own, so this is a status note, not an alarm.
    """
    now = datetime.now(timezone.utc)
    notice = _grader_notice_path()
    try:
        if notice.exists():
            last = datetime.fromisoformat(
                notice.read_text().strip().replace("Z", "+00:00"))
            if (now - last).total_seconds() < GRADER_NOTICE_COOLDOWN_SEC:
                return
    except Exception:
        pass
    try:
        notice.parent.mkdir(parents=True, exist_ok=True)
        notice.write_text(now.isoformat())
    except Exception:
        pass
    send_telegram(
        "\U0001f6d1 LLM 評分死咗\n"
        "signal 有偵測到，但每一個評分 call 都失敗，"
        "所以今輪冇任何單可以開。\n"
        "原因：%s\n"
        "5 個鐘嘅 Token Plan 窗口用完會自己回，唔使加值；"
        "窗口一開就會自動接住出 signal。" % str(err)[:220])


def llm_health_gate() -> int:
    """Return a non-zero exit code when the LLM grading path is dead.

    A scan in which every LLM call failed cannot produce a single graded
    signal. Reporting that as '0 signals, job green' is what let an
    exhausted Token Plan hide for a whole day. Fail loudly instead.
    """
    s = LLM_CALL_STATS
    if s["failures"] == 0:
        _clear_grader_notice()
        return 0
    if s["success"] > 0:
        # Partial degradation: some grades came back, so the scan still
        # works. Warn, but do not fail the job.
        print("::warning::LLM degraded - %s/%s LLM grading calls failed, %s succeeded" % (s["failures"], s["attempts"], s["success"]))
        for err in s["errors"][:3]:
            print("::warning::LLM error: %s" % err)
        return 0
    print("::error::LLM grading is completely unavailable - every LLM call failed, so no graded signal could be produced")
    for err in s["errors"][:5]:
        print("::error::LLM error: %s" % err)
    _notify_grader_down(s["errors"][0] if s["errors"] else "unknown error")
    return 1


def to_ny_time(iso_ts: str) -> str:
    """Convert ISO timestamp to NY time string."""
    try:
        dt = datetime.fromisoformat(iso_ts.replace('Z', '+00:00'))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        ny_dt = dt.astimezone(NY_TZ)
        return ny_dt.strftime('%Y-%m-%d %H:%M %Z')
    except Exception:
        return iso_ts
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

if "GITHUB_WORKSPACE" in os.environ:
    REPO = Path(os.environ["GITHUB_WORKSPACE"])
else:
    # Prefer real checkout (box: /home/box/repos/...); fall back to legacy sandbox path
    _here = Path(__file__).resolve().parents[2]
    REPO = _here if (_here / "automation").is_dir() else Path("/workspace/YW-concept-ki7409")

sys.path.insert(0, str(REPO / "automation" / "src"))

# YW detectors
from yw_indicators import (
    detect_rsi_divergence, detect_5020_pullback,
    detect_h_pattern, detect_3_pushes, detect_two_yang_one_yin,
)
from yw_indicators_extra import (
    detect_stair_pattern, detect_kell_setups, detect_crt,
)
from yw_indicators_argon import detect_argon_gold

# OCS BTC 5m
from ocs_btc_5m import compute_signal as ocs_compute_signal, K as OCS_K

# Data source
from data_source import fetch_bars

# Config
LIVE_DIR = REPO / "automation" / "reports" / "live_scan"
LIVE_DIR.mkdir(parents=True, exist_ok=True)
SIGNALS_FILE = LIVE_DIR / "signals.jsonl"
HEARTBEAT_FILE = LIVE_DIR / "heartbeat.json"
POSITIONS_FILE = LIVE_DIR / "positions.json"
TRADES_FILE = LIVE_DIR / "trades.jsonl"
STATS_FILE = LIVE_DIR / "stats.json"
# Candidates whose LLM grading failed (dead Token Plan, 429, unparseable
# reply). Held until the grader is healthy again, then either replayed
# inside a freshness + price-drift window or expired. See
# automation/src/pending_grades.py.
PENDING_FILE = LIVE_DIR / "pending_grades.jsonl"
# Verdicts the LLM already paid for. A setup that stays on the chart gets
# re-detected by every scan, and the grader has no memory of the answer it
# gave last time. This file is that memory. See automation/src/grade_cache.py.
GRADE_CACHE_FILE = LIVE_DIR / "grade_cache.json"
DAILY_DIR = LIVE_DIR / "daily"
DAILY_DIR.mkdir(parents=True, exist_ok=True)

TICKERS = [
    ("MNQ=F", "Micro Nasdaq"),
    ("MES=F", "Micro S&P"),
    ("M2K=F", "Micro Russell"),
    ("MGC=F", "Micro Gold"),
    # Gold front-month, quoted per troy ounce. There is no XAUUSD spot feed
    # available (yfinance has no XAUUSD=X / XAU=X), and GC=F is the closest
    # proxy: same per-ounce quoting as spot, with a basis that normally
    # stays under half a percent. Argon-Gold runs on GC=F rather than MGC=F
    # because both track the same gold — running the Argon SOP on both
    # would open the same trade twice.
    ("GC=F", "Gold Front-Month (XAUUSD proxy)"),
    ("BTC-USD", "BTC USD"),
]

# Market hours filter (skip non-24/7 tickers when market is closed)
# Futures market: Sun-Fri 6pm-5pm ET (closed Sat)
# Crypto: 24/7
def is_market_open(symbol: str) -> bool:
    """Check if market is open for this symbol (US Eastern time).

    CME Globex equity-index futures:
    - Opens:  Sunday 18:00 ET
    - Closes: Friday 17:00 ET

    The previous implementation judged the weekday and hour in HKT, which
    closed the market at Saturday 00:00 HKT — that is Friday 11:00 ET, six
    hours before the actual Friday close. Its own docstring said the close
    was "Friday 5pm ET = Saturday 5am HKT", so the code did not implement
    what it documented.

    The consequence was that the Friday US afternoon session, the busiest
    window of the week, was never scanned: over five weeks the same ET
    window (11:00-17:00) produced 25.5 fired signals on the day it was
    covered and 8.8 on the day it was skipped.

    Crypto trades 24/7.
    """
    # Crypto: 24/7
    if symbol in ("BTC-USD", "BTC=F", "ETH-USD"):
        return True
    # For futures: CME Globex hours, evaluated in US Eastern time.
    now_et = datetime.now(NY_TZ)
    weekday = now_et.weekday()  # 0=Mon, 4=Fri, 5=Sat, 6=Sun
    hour, minute = now_et.hour, now_et.minute
    if weekday == 6:              # Sunday: opens 18:00 ET
        return hour >= 18
    if weekday == 5:              # Saturday: closed all day
        return False
    if weekday == 4:              # Friday: closes 17:00 ET
        return (hour, minute) < (17, 0)
    # Monday-Thursday: open
    return True

def get_active_tickers() -> list:
    """Get tickers to scan based on market hours."""
    active = []
    for sym, name in TICKERS:
        if is_market_open(sym):
            active.append((sym, name))
        else:
            print(f"[live_scan] {sym}: market closed, skipping")
    return active

# B1 战法: 右侧交易，专攻 3 个标的 (MNQ, MGC, BTC)
B1_TICKERS = {"MNQ=F", "MGC=F", "BTC-USD"}

# Argon Gold SOP (docs/21) targets spot gold XAUUSD. There is no spot feed
# here, so the SOP runs on GC=F, the COMEX front-month gold future, which
# is quoted per troy ounce exactly like spot and therefore carries the
# SOP's absolute $5.00 stop cap over unchanged.
#
# It deliberately does NOT also run on MGC=F: both contracts track the same
# gold and are quoted per troy ounce, so the same setup would be opened
# twice. (An earlier version of this comment said their closes "agree only
# about a quarter of the time" — measured, that is wrong: the median
# difference is $0.10 on ~$4,140, and every sample was inside 0.05%.)
ARGON_GOLD_TICKERS = {"GC=F"}

# --- 13x4 parameter search (2026-12-09) ---------------------------------------
# Applied winners from
#   automation/reports/strategy_ranking/13x4_parameter_search_2026-12-08/
#   parameter_optimization_summary.csv
# (13 strategies x 4 futures x 60 calendar days of 5m bars; 45-day training
# in three 15-day folds, 15-day holdout used once, $5 round-turn cost.)
#
# Only the strategies that had an exposed, searched parameter are listed.
# The remaining nine stay on their repository defaults, exactly as the
# search reported them.
# Strategy name → (detector_fn, required_args, weight, timeframe)
STRATEGIES = {
    "H-Pattern":     {"fn": "h_pattern",     "args": {}, "weight": 1.2, "tf": "5m"},
    "3-Pushes":      {"fn": "3_pushes",      "args": {}, "weight": 1.0, "tf": "5m"},
    "Two-Yang":      {"fn": "two_yang",      "args": {"body_ratio": 0.2, "allow_short": True}, "weight": 0.8, "tf": "15m"},
    "RSI-Div":       {"fn": "rsi_div",       "args": {"resample_15m": True, "lookback": 20, "ema_filter": True, "volume_filter": True, "min_strength": 40}, "weight": 0.7, "tf": "15m", "llm_optimized": True},  # LLM-iter 2026-08-25: weight 1.1→0.7, 15min, +EMA+vol
    "50-20-Pullback":{"fn": "pb_5020",       "args": {"lookback": 50}, "weight": 1.0, "tf": "5m"},
    "Stair":         {"fn": "stair",         "args": {}, "weight": 0.9, "tf": "5m"},
    "B1":            {"fn": "b1",            "args": {}, "weight": 1.0, "tf": "5m/15min/1h", "llm_optimized": True},
    "B1-3in1":       {"fn": "b1_3in1",       "args": {}, "weight": 1.0, "tf": "5m", "llm_optimized": True, "multi_asset": True},
    "Kell-Cycle":    {"fn": "kell",          "args": {}, "weight": 0.9, "tf": "5m"},
    "CRT":           {"fn": "crt",           "args": {"needs_4h": True, "use_last_raid": False, "max_raid_depth_pct": 0.1, "mss_bars": 1, "min_crt_range_pct": None}, "weight": 1.1, "tf": "5m+4h"},
    "OCS-BTC-5m":    {"fn": "ocs",           "args": {"needs_btc": True}, "weight": 1.0, "tf": "5m"},
    # Argon Gold SOP (docs/21): 15M box + M5 confirmation, gold only.
    # The absolute $5.00 stop cap in the SOP is spot-gold dollars; on MGC=F
    # (10 troy oz per contract) it maps to $0.50 of price distance.
    "Argon-Gold":    {"fn": "argon_gold",    "args": {"gold_only": True}, "weight": 1.0, "tf": "5m/15m/1h", "llm_optimized": True},
}

# === LLM auto-optimization overrides (param_optimizer.py writes this) ===
# Before 2026-10-07 `weight` above was DEAD CONFIG — written but never read, so
# every "LLM iteration" since August had zero runtime effect. This loader makes
# weight/min_strength live, and confidence is scaled by weight at signal build.
try:
    _ov_path = Path(__file__).resolve().parents[1] / "config" / "strategy_overrides.json"
    _ov_data = json.loads(_ov_path.read_text()) if _ov_path.exists() else {}
except Exception:
    _ov_data = {}

for _sname, _cfg in STRATEGIES.items():
    _ov = _ov_data.get(_sname)
    if not isinstance(_ov, dict):
        continue
    if isinstance(_ov.get("weight"), (int, float)):
        _cfg["weight"] = float(_ov["weight"])
        _cfg["llm_optimized"] = True
    if isinstance(_ov.get("min_strength"), int):
        _cfg["min_strength"] = int(_ov["min_strength"])
    if _ov.get("resample_tf"):
        _cfg.setdefault("args", {})["resample_tf"] = _ov["resample_tf"]

# 13x4 parameter search (2026-12-09): min_strength is declared per strategy
# in args. Lift it onto the strategy entry so the signal-build gate can
# read it, and so the existing strategy_overrides path (which also sets
# min_strength) stays live instead of dead config.
for _sname, _cfg in STRATEGIES.items():
    _ms = _cfg.get("args", {}).get("min_strength")
    if isinstance(_ms, int):
        _cfg["min_strength"] = int(_ms)

# Data-driven overrides take precedence over LLM-proposed ones: the model
# decides from realised PF/WR/RR with Bayesian shrinkage, the LLM only vetoes.
# (weight_optimizer.py, 2026-10-08)
try:
    _wo_path = Path(__file__).resolve().parents[1] / "config" / "weight_overrides.json"
    _wo_data = json.loads(_wo_path.read_text()) if _wo_path.exists() else {}
    for _sname, _cfg in STRATEGIES.items():
        _wov = _wo_data.get(_sname)
        if isinstance(_wov, dict) and isinstance(_wov.get("weight"), (int, float)):
            _cfg["weight"] = float(_wov["weight"])
            _cfg["weight_optimized"] = True
except Exception:
    pass

STRATEGY_WEIGHT = {k: v.get("weight", 1.0) for k, v in STRATEGIES.items()}


TG_CHAT = os.environ.get("TELEGRAM_CHAT_ID")
AI_TOKEN = os.environ.get("AI_TRADER_TOKEN")
MINIMAX_KEY = os.environ.get("MINIMAX_API_KEY")
MINIMAX_URL = "https://api.minimax.io/v1/chat/completions"
MINIMAX_MODEL = "MiniMax-M3"

# Min LLM confidence to fire signal (lowered from 55 → 40 to capture more actionables)
LLM_MIN_CONF = 40
LLM_MIN_CONF_BTC = 30  # Lower threshold for BTC (more volatile, fewer A/B signals)
# Min detector strength to invoke LLM
DETECTOR_MIN_PRESENT = True
# Acceptable grades (A=strong, B=actionable, C=marginal but still fire with low conf).
# P0 gate (2026-09-16): Grade C is auto-skipped for OPENING positions (logged to signals.jsonl only).
ACCEPTABLE_GRADES = ("A", "B", "C")

# ===========================================================================================
# P0 OPEN-POSITION GATES (2026-09-16)
# ===========================================================================================
# These are post-LLM-grade hard gates that override LLM accept/dismiss decisions.
# Reason: LLM grading + detector output alone produced too many unviable positions:
#   - H-Pattern firing at pullback 98% ("結構失效 / 似 noise" → still opened C-grade LONG)
#   - Same ticker opening BOTH long + short simultaneously on conflicting setups
#   - Grade C noise piling up with same SL/TP template
# Hard rules win over LLM judgement. Numeric gates, not prompt parsing.

# H-Pattern pullback must be <50% per YW playbook. Above that, H-formation has fully
# collapsed and the signal is structurally invalid (was previously fired as Grade C).
# Apply abs() so -99 (down-trend exhaustion) and +99 (up-trend exhaustion) are both caught.
H_PATTERN_PULLBACK_MAX_PCT = 50.0

# Grade C: keep paper-grade logging for LLM data, but DO NOT auto-open real positions.
# (Paper mode is for testing strategies, not for testing C-grade noise.)
BLOCK_GRADE_C_OPEN = True

# CRT distance_from_mss gate (v3 — 2026-09-17 user review):
#   "文案已寫 MSS 未確認、價仍在雙均線下。Partial CRT ≠ 開倉"
#   "CRT B 級追價係而家最大漏油"
# CRT signal must be within 0.3×range of MSS confirmation. Beyond that = price has
# already traveled past the structure-confirmation level; this is the classic
# "追空 RR 差、等 MSS" pattern (16:32 NY 9/16 cost us −$128 across MES/MNQ CRT shorts).
# CRT detector may emit present=True when raid + MSS are technically satisfied, but
# if last_close has run > 0.3×range past MSS, the entry is chasing, not confirming.
CRT_MSS_DISTANCE_MAX_RATIO = 0.3

# Analyst circuit breaker (v3 — 2026-09-17 user review):
#   "Analyst >50% fail → 理論全停"
#   "Analyst 78/78 failed 仍開倉"
# If Tech Analyst chart generation failure rate > threshold for THIS scan's batch
# (computed live, not 24h cumulative), ALL open positions halt. Persistent state file
# survives concurrent runs. TTL 2h auto-recover; but N consecutive successful scans
# (charts_failed < 20% of charts_total) are required to re-arm.
ANALYST_BREAKER_FAIL_THRESHOLD = 0.50
ANALYST_BREAKER_TTL_HOURS = 2
ANALYST_BREAKER_RECOVERY_SCANS = 3  # need 3 consecutive scans with <20% fail to clear
ANALYST_BREAKER_MIN_SAMPLE = 5      # need ≥5 attempted charts to even consider tripping
ANALYST_BREAKER_STATE_FILE = LIVE_DIR / "circuit_breaker.json"

# P0.5: same ticker + same direction = stacking. Cap at 1 signal per ticker per direction
# to prevent 4 strategies × 1 ticker on the same SL/TP template.
BLOCK_STACKING_PER_TICKER = True

# v5 — Ticker/session-based gates (2026-09-23 user review of 9/21-9/22 trades)
# EVIDENCE (from 7-day rolling, 135 closed trades):
#   Stair BTC: 4 trades -$210 net (1 outlier +$444); 87-bar SL 22:01 = over-night hold
#   Stair MES: 5 trades -$11, no winners
#   Stair RTH Close (14-16 ET): n=1 small; Asia/Late (20-02 ET): n=8 mixed
#   3-Pushes BTC: 7 trades, avg 63.7 bars hold, -$541 — BTC overnight bleed
#   3-Pushes RTH Close (14-16 ET): n=7 -$526, biggest session drag
#   50-20 MGC: 2 trades 0/2 wins, -$8
#   RSI-Div BTC: 4 trades, 25% WR, -$989 — paper filter, not real risk
#
# Hard rules per user directive 2026-09-23:
#   1. Stair: ban BTC + MES tickers entirely; ban RTH Close + Asia/Late + Lunch sessions
#   2. 3-Pushes: ban BTC ticker; ban RTH Close + Asia/Late sessions
#   3. 50-20-Pullback: ban MGC ticker (0/2 wins, low cost)
#   4. RSI-Div: paper-only default; allow Grade A + non-BTC live only
#   5. TTrades: cap units at 0.5 BTC / $43k notional
#   6. Stair: time-windowed stacking (no second same-ticker-same-direction within 4h)

# Tickers to fully ban per strategy (v5)
STAIR_BAN_TICKERS = {"BTC-USD", "MES=F"}
PUSHES_BAN_TICKERS = {"BTC-USD"}
PULLBACK_5020_BAN_TICKERS = {"MGC=F"}

# CRT on gold: MGC=F and GC=F are the SAME metal, quoted per troy ounce.
# Measured over 10 minutes where both fired, the median price difference
# was $0.10 on ~$4,140 — 0.0024% — and every sample was inside 0.05%.
# (The old comment here claimed the closes "agree only about a quarter of
# the time"; that was wrong, and it is why this rule was never applied
# to CRT.) The Argon SOP already runs on GC=F only, for exactly this
# reason. CRT did not, and on 2026-10-21 it opened the same gold setup
# twice: MGC=F long @ 4150.60 and GC=F long @ 4150.30, same bar, same
# direction, two positions on one underlying.
#
# CRT keeps MGC=F — it has 112 closed trades of history there, and MGC's
# 10-oz contract sizes a $50-risk book ten times finer than GC's 100 oz.
# GC=F stays for Argon, which needs the front-month contract.
CRT_BAN_TICKERS = {"GC=F"}

# Session tags to ban per strategy (v5)
STAIR_BAN_SESSIONS = {"RTH_Close", "AsiaLate", "Lunch"}
PUSHES_BAN_SESSIONS = {"RTH_Close", "AsiaLate"}

# RSI-Div paper-only default (v5) — live only when Grade A + non-BTC
RSI_DIV_PAPER_ONLY = True

# Stair time-windowed stacking (v5) — second same-ticker-same-direction within 4h blocks
STAIR_REENTRY_COOLDOWN_HOURS = 4

# 50-20 Pullback EMA-distance gate (v4.1 — 2026-09-21 user review):
#   "已離開早段回踩" / "再貼 EMA 0.06% 係延續單, 唔係新金叉"
#   "唔追 81.5 之上嘅 50-20 多"
# A 50-20 pullback is only valid when price is genuinely pulling back to EMA20.
# Detector emits `distance_to_ema20_pct` in percent; threshold 0.1% (i.e. raw decimal
# 0.001). Past that, the price has drifted too far from the moving average for the
# setup to be a "pullback" — it's a chase into a one-sided trend, identical to the
# CRT chase problem. 9/20 evidence: BTC distance 0.06% (11:28) was the boundary case
# (kept), 21:27 onward price ramped to 81.5 → distance > 0.1% (skipped).
PULLBACK_5020_EMA_DISTANCE_MAX_PCT = 0.1  # percent; detector returns 0.08 = 0.08%

# v5.2 — CRT min SL distance + cross-batch dedup cooldown (2026-09-24 user review)
# EVIDENCE (9/24 pipeline activity):
#   Bug 1: 50-20 BTC opened 2 LONG positions 13 min apart (conf 82 + 80) at 9/24
#          01:38 + 01:51 EDT. Same ticker + same direction + same strategy. The
#          per-batch P0.5 stacking (Gate 4) only catches same-batch duplicates.
#          Cross-batch (i.e. next live_scan cycle) re-entries slip through.
#   Bug 2: CRT MGC bearish @ 4,323.70 opened 9/24 01:00 EDT with SL distance
#          5.09 pts = 0.118% of entry. SL hit in 1 bar / 4 min. Two consecutive
#          CRT MGC trades both failed this way; LLM text said "止損距窄需嚴控倉位"
#          but the system accepted. Tickers like MGC have ~$5 typical 5m bar noise,
#          so SL must be at least 0.15% of entry (≈ $6.50 on MGC @ $4,300) to
#          survive 1 standard tick-noise bar.

# Strategies subject to cross-batch cooldown (per-ticker-per-direction-per-strategy).
# Stair has its own Gate 5 (4h cooldown) since v5. 50-20 / 3-Pushes / CRT did NOT,
# allowing cross-batch dupes through.
COOLDOWN_STRATEGIES = {"50-20-Pullback", "3-Pushes", "CRT"}
COOLDOWN_HOURS = 4  # block re-entry of same (strategy, ticker, normalized_direction)

# CRT min SL distance as % of entry. Below this → SKIP. 0.15% covers MGC tick noise.
CRT_MIN_SL_DISTANCE_PCT = 0.15

# Grade ranking for stacking resolution: lower = stronger. A wins, B second, others unknown.
GRADE_RANK = {"A": 0, "B": 1}


def parse_dt_any(ts):
    """Robustly parse an ISO timestamp string to a tz-aware datetime (UTC).

    Accepts trailing 'Z' as UTC. Returns None on failure.
    """
    if ts is None:
        return None
    if isinstance(ts, datetime):
        return ts if ts.tzinfo else ts.replace(tzinfo=timezone.utc)
    if not isinstance(ts, str):
        return None
    s = ts.strip()
    if not s:
        return None
    try:
        if s.endswith("Z"):
            s = s[:-1] + "+00:00"
        return datetime.fromisoformat(s)
    except Exception:
        return None


def _ny_session_of(dt_utc) -> str:
    """Classify a UTC datetime into an NY session bucket.
    Used by v5 ticker/session gates. Returns one of:
      LDLZ, AsiaPreMkt, NYKZ_Open, NYKZ_Mid, Lunch, RTH_Close, PostMkt, AsiaLate
    """
    if dt_utc is None:
        return ""
    if dt_utc.tzinfo is None:
        dt_utc = dt_utc.replace(tzinfo=timezone.utc)
    try:
        ny = dt_utc.astimezone(NY_TZ)
    except Exception:
        ny = dt_utc
    h, m = ny.hour, ny.minute
    if 2 <= h < 5:
        return "LDLZ"
    if 5 <= h < 8 or (h == 8 and m < 30):
        return "AsiaPreMkt"
    if (h == 8 and m >= 30) or h == 9:
        return "NYKZ_Open"
    if 10 <= h < 11:
        return "NYKZ_Mid"
    if 11 <= h < 14:
        return "Lunch"
    if 14 <= h < 16:
        return "RTH_Close"
    if 16 <= h < 20:
        return "PostMkt"
    return "AsiaLate"


def _normalize_direction(direction: str) -> str:
    """Normalize detector / LLM direction strings to long/short/unknown.

    Without normalization, 3-Pushes 'up' would NOT conflict with Stair 'short' (string
    mismatch). All detectors should report direction in {long, short} but the reality
    is that several detectors use {up, down, bullish, bearish, buy, sell} interchangeably.
    Unknown = fail-closed for conflict detection (treated as own class, won't trigger
    conflict against long OR short, but won't stack either).
    """
    if not direction:
        return "unknown"
    d = str(direction).strip().lower()
    if d in ("long", "buy", "up", "bullish", "l"):
        return "long"
    if d in ("short", "sell", "down", "bearish", "s"):
        return "short"
    return "unknown"


def _read_circuit_breaker() -> dict:
    """Read analyst circuit-breaker state file. Returns {} if absent/invalid."""
    try:
        if ANALYST_BREAKER_STATE_FILE.exists():
            return json.loads(ANALYST_BREAKER_STATE_FILE.read_text() or "{}")
    except Exception:
        pass
    return {}


def _check_circuit_breaker() -> tuple:
    """Check analyst circuit breaker state. Returns (allow_open: bool, reason: str).

    State file schema (automation/state/live_scan/circuit_breaker.json):
      {
        "open": bool,
        "opened_at": iso-utc,
        "until": iso-utc,            # TTL expiry
        "reason": str,
        "consecutive_good_scans": int # increments each scan with fail<20%; clears when ≥N
      }

    Returns:
      (True, "ok") — circuit closed or expired; allow opens
      (False, "<why>") — circuit OPEN; reject all opens
    """
    state = _read_circuit_breaker()
    if not state.get("open"):
        return True, "circuit closed (or uninitialized)"
    # Check TTL
    until_str = state.get("until")
    if until_str:
        try:
            from datetime import datetime, timezone
            until = datetime.fromisoformat(until_str.replace('Z', '+00:00'))
            now = datetime.now(timezone.utc)
            if now >= until:
                # TTL expired — try to auto-clear if recovery counter sufficient
                good = int(state.get("consecutive_good_scans", 0))
                if good >= ANALYST_BREAKER_RECOVERY_SCANS:
                    state["open"] = False
                    state["consecutive_good_scans"] = 0
                    state["cleared_at"] = now.isoformat()
                    state["cleared_reason"] = "TTL expired + N-success recovery"
                    try:
                        ANALYST_BREAKER_STATE_FILE.write_text(json.dumps(state, indent=2))
                    except Exception:
                        pass
                    return True, f"circuit auto-cleared (TTL + {good} good scans)"
                return False, f"circuit open (TTL expired but only {good}/{ANALYST_BREAKER_RECOVERY_SCANS} good scans)"
        except Exception:
            pass
    return False, f"circuit open: {state.get('reason', 'unknown')}"


def _apply_open_gates(fired_signals: list) -> tuple:
    """Apply P0 + P0.5 hard gates to fired signals. Returns (kept, gated_out).

    Hard rules (override any LLM grading, numeric — never parse prompt text):
      1. Grade C: no auto-open. Log to signals.jsonl only. (P0)
      2. H-Pattern:
           - pullback_pct missing  → reject (fail-closed)
           - abs(pullback_pct) > 50 → reject (YW invalid; -99 and +99 both treated)
      3. Direction conflict (per-ticker): if NORMALIZED direction set has BOTH
         long + short in this batch, skip ALL of that ticker. Don't pick a side.
      4. P0.5 Stacking (per-ticker, per-direction): if same ticker has ≥2 strategies
         pointing same direction, keep only the strongest (A > B; ties broken by
         confidence). Prevents 4 strategies × 1 BTC on shared ATR.

    Order matters: C → H-Pattern → conflict → stacking.

    Returns:
        kept: signals that should open positions + send chart + publish AI-Trader
        gated_out: signals that were rejected; still logged to signals.jsonl with
                   gate_skip field set for LLM data collection
    """
    # === PRE-CHECK: Analyst circuit breaker (v3) ===
    # If Tech Analyst charts are mostly failing, ALL opens halt regardless of LLM grade.
    # Reading circuit state file is shared with tech_analyst.py — see _read_circuit_breaker().
    kept = []
    gated = []
    allow_open, breaker_reason = _check_circuit_breaker()
    if not allow_open:
        for sig in fired_signals:
            sig["gate_skip"] = f"CIRCUIT BREAKER: {breaker_reason} — no auto-open while Analyst degraded"
            gated.append(sig)
        print(f"[gate] 🛑 CIRCUIT BREAKER OPEN: {breaker_reason} → {len(fired_signals)} signals gated")
        return [], gated

    for sig in fired_signals:
        strat = sig.get("strategy", "?")
        # === Gate 1: Grade C no auto-open (P0) ===
        if BLOCK_GRADE_C_OPEN and sig.get("grade") == "C":
            sig["gate_skip"] = "Grade C: no auto-open (logged for LLM data only)"
            gated.append(sig)
            continue
        # === Gate 2: H-Pattern pullback (P0) ===
        #   - Missing pullback_pct → fail-closed (reject)
        #   - abs(pullback_pct) > 50 → reject (-99 and +99 both caught)
        if strat == "H-Pattern":
            if "pullback_pct" not in sig or sig.get("pullback_pct") is None:
                sig["gate_skip"] = "H-Pattern missing pullback_pct (fail-closed)"
                gated.append(sig)
                continue
            try:
                pb_f = float(sig["pullback_pct"])
            except (TypeError, ValueError):
                sig["gate_skip"] = "H-Pattern pullback_pct non-numeric (fail-closed)"
                gated.append(sig)
                continue
            if abs(pb_f) >= H_PATTERN_PULLBACK_MAX_PCT:
                sig["gate_skip"] = (
                    f"H-Pattern |pullback| {abs(pb_f):.1f}% >= {H_PATTERN_PULLBACK_MAX_PCT:.0f}% (YW invalid)"
                )
                gated.append(sig)
                continue
        # === Gate 2.5: CRT distance_from_mss (v3 — 2026-09-17) ===
        # "Partial CRT ≠ 開倉" — if price has run > 0.3×range past MSS confirmation,
        # the entry is chasing, not confirming. CRT detector may emit present=True
        # when raid+MSS are technically satisfied, but the chase risk breaks R:R.
        # Numeric: distance_from_mss = |last_close - mss| / range
        # range = raid_size (CRTHigh - CRTLow for bullish, or vice versa).
        if strat == "CRT":
            # CRT detector returns mss_confirm (not mss_price/MSS) — try all keys
            mss = (sig.get("mss_confirm") or sig.get("mss_price")
                   or sig.get("mss") or sig.get("MSS"))
            last = sig.get("last_close", 0)
            # For bullish CRT, raid_high = CRTHigh (above market); raid_low = CRTLow (sweep below)
            # For bearish CRT, raid_high = sweep-above-high; raid_low = CRTLow
            # Either way, range = max(raid_high, crt_high) − min(raid_low, crt_low)
            raid_high = (sig.get("raid_high") or sig.get("CRTHigh")
                         or sig.get("crt_high"))
            raid_low = (sig.get("raid_low") or sig.get("CRTLow")
                        or sig.get("crt_low"))
            if mss is not None and raid_high is not None and raid_low is not None:
                try:
                    mss_f = float(mss)
                    high_f = float(raid_high)
                    low_f = float(raid_low)
                    last_f = float(last) if last else 0
                    rng = abs(high_f - low_f)
                    if rng > 0 and last_f > 0:
                        dist = abs(last_f - mss_f) / rng
                        if dist > CRT_MSS_DISTANCE_MAX_RATIO:
                            sig["gate_skip"] = (
                                f"CRT chasing: distance_from_mss={dist:.2f}×range "
                                f"(> {CRT_MSS_DISTANCE_MAX_RATIO:.1f}); entry too far from MSS"
                            )
                            gated.append(sig)
                            print(f"[gate] CRT chasing {sig.get('ticker','?')} dist={dist:.2f} → SKIP")
                            continue
                except (TypeError, ValueError):
                    pass  # missing/bad data → don't block on this gate (other gates still apply)
        # === Gate 2.10: Stair ticker + session ban (v5 — 2026-09-23) ===
        # 7-day evidence: BTC Stair 4 trades net -$210 + 87-bar overnight; MES 5 trades no
        # winners; RTH_Close/AsiaLate/Lunch sessions net losers. Direction is "short" only.
        if strat == "Stair":
            tk = sig.get("ticker", "")
            if tk in STAIR_BAN_TICKERS:
                sig["gate_skip"] = (
                    f"Stair ban ticker {tk}: 7-day live loss "
                    f"(BTC -$210 net + overnight; MES -$11 no winners)"
                )
                gated.append(sig)
                print(f"[gate] Stair ban ticker {tk} → SKIP")
                continue
            try:
                sess = _ny_session_of(parse_dt_any(sig.get("ts")))
            except Exception:
                sess = ""
            if sess in STAIR_BAN_SESSIONS:
                sig["gate_skip"] = (
                    f"Stair ban session {sess}: 7-day net loss "
                    f"(RTH Close / AsiaLate / Lunch all drag)"
                )
                gated.append(sig)
                print(f"[gate] Stair ban session {sess} → SKIP")
                continue
        # === Gate 2.11: 3-Pushes ticker + session ban (v5 — 2026-09-23) ===
        # 7-day evidence: BTC 3-Pushes 7 trades avg 63.7 bars hold -$541 (overnight bleed);
        # RTH Close 14-16 ET n=7 -$526 (worst session); direction normalize bug fixed in
        # detect_3_pushes but session/ticker still block.
        if strat == "3-Pushes":
            tk = sig.get("ticker", "")
            if tk in PUSHES_BAN_TICKERS:
                sig["gate_skip"] = (
                    f"3-Pushes ban ticker {tk}: 7-day BTC avg 63.7 bars hold, -$541 net"
                )
                gated.append(sig)
                print(f"[gate] 3-Pushes ban ticker {tk} → SKIP")
                continue
            try:
                sess = _ny_session_of(parse_dt_any(sig.get("ts")))
            except Exception:
                sess = ""
            if sess in PUSHES_BAN_SESSIONS:
                sig["gate_skip"] = (
                    f"3-Pushes ban session {sess}: RTH_Close -$526 + AsiaLate bleed"
                )
                gated.append(sig)
                print(f"[gate] 3-Pushes ban session {sess} → SKIP")
                continue
        # === Gate 2.12: 50-20-Pullback ticker ban (v5 — 2026-09-23) ===
        # MGC 2 trades 0/2 wins, low cost ban. Doesn't affect BTC/MNQ engine (+$1066).
        if strat == "50-20-Pullback":
            tk = sig.get("ticker", "")
            if tk in PULLBACK_5020_BAN_TICKERS:
                sig["gate_skip"] = (
                    f"50-20-Pullback ban ticker {tk}: 7-day 0/2 wins, -$8 net"
                )
                gated.append(sig)
                print(f"[gate] 50-20-Pullback ban ticker {tk} → SKIP")
                continue
        # === Gate 2.14: CRT gold ticker ban (2026-10-21) ===
        # MGC=F and GC=F are the same metal quoted per troy ounce, so a
        # setup on both opens the same trade twice. Argon-Gold already
        # runs on GC=F only. CRT did not, and opened MGC=F long @ 4150.60
        # and GC=F long @ 4150.30 on the same bar on 2026-10-21.
        if strat == "CRT":
            tk = sig.get("ticker", "")
            if tk in CRT_BAN_TICKERS:
                sig["gate_skip"] = (
                    f"CRT ban ticker {tk}: same gold as MGC=F — the setup "
                    f"would be opened twice"
                )
                gated.append(sig)
                print(f"[gate] CRT ban ticker {tk} → SKIP")
                continue
        # === Gate 2.13: RSI-Div paper-only default (v5 — 2026-09-23) ===
        # 7-day: 6 trades -$1000 (4 BTC + 2 MGC); all 4 BTC losses. Until LLM dumps the
        # actual ticket reasons for the BTC losses, default to paper-only. Allow live only
        # if Grade A AND ticker is non-BTC.
        if RSI_DIV_PAPER_ONLY and strat == "RSI-Div":
            tk = sig.get("ticker", "")
            gr = sig.get("grade", "?")
            if gr != "A" or tk == "BTC-USD":
                sig["gate_skip"] = (
                    f"RSI-Div paper-only (grade={gr}, ticker={tk}); "
                    f"7-day live -$1000; live requires Grade A AND non-BTC"
                )
                gated.append(sig)
                print(f"[gate] RSI-Div paper-only grade={gr} {tk} → SKIP")
                continue
        # === Gate 2.8: CRT min SL distance (v5.2 — 2026-09-24) ===
        # 7-day + 9/24 evidence: CRT MGC opened @ 4,323.70 with SL=4,328.07 →
        # 5.09 pts = 0.118% of entry. SL hit in 1 bar / 4 min because MGC 5m noise
        # routinely moves $5+. LLM text flagged the issue but the gate accepted.
        # Hard floor: sl_dist / entry must be >= CRT_MIN_SL_DISTANCE_PCT.
        if strat == "CRT":
            try:
                entry_f = float(sig.get("last_close", 0) or 0)
                sl_f = float(sig.get("sl", 0) or 0)
                if entry_f > 0 and sl_f > 0:
                    dist_pct = abs(entry_f - sl_f) / entry_f * 100
                    if dist_pct < CRT_MIN_SL_DISTANCE_PCT:
                        sig["gate_skip"] = (
                            f"CRT SL too tight: dist={dist_pct:.3f}% "
                            f"< {CRT_MIN_SL_DISTANCE_PCT:.2f}%; "
                            f"ticker 5m noise routinely exceeds this → 1-bar stop-out"
                        )
                        gated.append(sig)
                        print(f"[gate] CRT SL too tight {sig.get('ticker','?')} dist={dist_pct:.3f}% → SKIP")
                        continue
            except (TypeError, ValueError):
                pass  # missing/bad data → don't block (other gates still apply)
        # === Gate 2.7: 50-20 Pullback EMA-distance (v4.1 — 2026-09-21) ===
        # If price has drifted >0.1% from EMA20, this is no longer a real pullback —
        # it's a chase into a one-sided trend. Detector already classifies >0.5% as
        # "above_ema20" (single-direction), but the 0.1% threshold is a stricter
        # user-defined edge that catches earlier drift (e.g. 21:27 BTC cases where
        # price had ramped past the original pullback window).
        if strat == "50-20-Pullback":
            dist_pct = sig.get("distance_to_ema20_pct")
            if dist_pct is not None:
                try:
                    dist_f = float(dist_pct)
                    # Use abs() — long/short can both drift away from EMA20
                    if abs(dist_f) > PULLBACK_5020_EMA_DISTANCE_MAX_PCT:
                        sig["gate_skip"] = (
                            f"50-20 drift: distance_to_ema20={dist_f:+.3f}% "
                            f"|{abs(dist_f):.3f}% > {PULLBACK_5020_EMA_DISTANCE_MAX_PCT:.3f}%; "
                            f"not a real pullback — price has run past EMA20"
                        )
                        gated.append(sig)
                        print(f"[gate] 50-20 drift {sig.get('ticker','?')} dist={dist_f:+.3f}% → SKIP")
                        continue
                except (TypeError, ValueError):
                    pass  # missing/bad data → don't block (other gates still apply)
        # === Gate 2.6: Stacking (per-ticker, per-direction) (P0.5) ===
        # already handled below; placeholder removed
        kept.append(sig)

    # === Gate 3: Direction conflict (per-ticker, normalized) ===
    # After C + H-Pattern filter, group remaining signals by ticker. If any ticker has
    # NORMALIZED directions covering BOTH 'long' and 'short', skip ALL of that ticker.
    by_ticker = {}
    for sig in kept:
        sig["_normalized_dir"] = _normalize_direction(sig.get("direction", ""))
        by_ticker.setdefault(sig.get("ticker", "?"), []).append(sig)
    post_conflict_kept = []
    for ticker, sigs in by_ticker.items():
        dirs = {s["_normalized_dir"] for s in sigs if s["_normalized_dir"] in ("long", "short")}
        if len(dirs) > 1:
            # Conflict: long + short on same ticker. Skip ALL.
            raw_dirs = sorted({s.get("direction", "?") for s in sigs})
            for s in sigs:
                s["gate_skip"] = (
                    f"Direction conflict on {ticker}: normalized {{{','.join(sorted(dirs))}}} "
                    f"raw {raw_dirs} both fired — skip both"
                )
            gated.extend(sigs)
            print(f"[gate] ⚠️  {ticker}: direction conflict {sorted(dirs)} → skipped both ({len(sigs)} signals)")
        else:
            post_conflict_kept.extend(sigs)

    # === Gate 4: Stacking (per-ticker, per-direction) (P0.5) ===
    # If same ticker + same direction has ≥2 strategies, keep only the strongest grade.
    # Ties (e.g. two B's) broken by confidence desc. Prevents 4 strategies × 1 ticker
    # from sharing one ATR/SL/TP template.
    final_kept = []
    if BLOCK_STACKING_PER_TICKER:
        stack_by_key = {}
        for sig in post_conflict_kept:
            key = (sig.get("ticker", "?"), sig.get("_normalized_dir", "unknown"))
            stack_by_key.setdefault(key, []).append(sig)
        for (ticker, ndir), sigs in stack_by_key.items():
            if len(sigs) <= 1:
                final_kept.extend(sigs)
                continue
            # Sort: best grade first (A=0, B=1, others=2), then confidence desc
            def _stack_key(s):
                return (GRADE_RANK.get(s.get("grade", "?"), 2), -int(s.get("confidence", 0)))
            sigs_sorted = sorted(sigs, key=_stack_key)
            winner = sigs_sorted[0]
            losers = sigs_sorted[1:]
            for s in losers:
                s["gate_skip"] = (
                    f"Stacking on {ticker} {ndir}: kept strongest {winner['strategy']} "
                    f"[{winner.get('grade')}] conf={winner.get('confidence')}; "
                    f"this {s['strategy']} [{s.get('grade')}] conf={s.get('confidence')}"
                )
            gated.extend(losers)
            print(
                f"[gate] ⚖️  {ticker} {ndir}: {len(sigs)} stacked strategies → "
                f"kept {winner['strategy']} [{winner.get('grade')}] "
                f"(skipped {len(losers)}): {[l['strategy'] for l in losers]}"
            )
            final_kept.append(winner)
    else:
        final_kept = post_conflict_kept

    return final_kept, gated
# BTC-USD: all 10 strategies must scan it 24/7
BTC_FORCE_MODE = True
# BTC-only detectors (don't restrict other tickers)
BTC_PRIORITY_STRATEGIES = ["50-20-pullback", "crt", "kell-cycle", "two-yang", "h-pattern", "rsi-div"]
# Boost LLM confidence for BTC by +10 (volatility bonus)
BTC_CONFIDENCE_BOOST = 10
# Lower detector strength threshold for BTC (more signals through)
BTC_DETECTOR_MIN_STRENGTH = 40  # vs default 60
# Force fire BTC signals even at C grade
BTC_FORCE_FIRE = True


def fetch_ticker_data(ticker: str) -> dict:
    """Fetch 5m + 1h bars for a ticker. Returns dict with both DataFrames."""
    out = {"ticker": ticker, "ts": datetime.now(timezone.utc).isoformat()}
    try:
        # 5m bars (last 5 days, enough for all 5m detectors)
        df_5m = fetch_bars(ticker, days=5, interval_min=5)
        if df_5m is None or df_5m.empty:
            out["err_5m"] = "empty dataframe"
        else:
            out["df_5m"] = df_5m
            out["n_5m"] = len(df_5m)
    except Exception as e:
        out["err_5m"] = f"{type(e).__name__}: {str(e)[:100]}"
    # 4h bars for CRT (now includes BTC in BTC_FORCE_MODE)
    if BTC_FORCE_MODE or ticker != "BTC-USD":
        try:
            df_1h = fetch_bars(ticker, days=30, interval_min=60)
            if df_1h is not None and not df_1h.empty:
                df_4h = df_1h.resample("4h").agg({
                    "Open": "first", "High": "max", "Low": "min",
                    "Close": "last", "Volume": "sum"
                }).dropna()
                out["df_4h"] = df_4h
                out["n_4h"] = len(df_4h)
                out["df_1h"] = df_1h  # 1h bars for B1 (BBI/KDJ work better on 1h)
                out["n_1h"] = len(df_1h)
        except Exception as e:
            out["err_4h"] = str(e)[:100]
    return out




def compute_atr(df, period=14):
    """Compute ATR from OHLCV DataFrame."""
    if df.empty or len(df) < period:
        return 0.0
    h = df["High"]
    l = df["Low"]
    c = df["Close"]
    tr = pd.concat([
        h - l,
        (h - c.shift()).abs(),
        (l - c.shift()).abs()
    ], axis=1).max(axis=1)
    return float(tr.rolling(period).mean().iloc[-1])


# Exit configurations learned by the RL iteration agent. Keyed by strategy
# name; written by rl_iterate.py. These override the book's shared exit
# template for the strategies that earned them.
def load_exit_overrides() -> dict:
    p = Path(__file__).resolve().parents[1] / "config" / "exit_overrides.json"
    if not p.exists():
        return {}
    try:
        data = json.loads(p.read_text())
        out = {}
        for k, v in data.items():
            if k.startswith("_") or not isinstance(v, dict):
                continue
            cfg = v.get("config")
            if isinstance(cfg, dict):
                out[k] = cfg
        return out
    except Exception:
        return {}


EXIT_OVERRIDES = load_exit_overrides()


def load_agent_params() -> dict:
    """Per-agent parameters chosen by the backtest optimiser.

    Only entries that were validated on the holdout carry a configuration
    that differs from the book template; everything else keeps the
    template. The optimiser writes the holdout baseline alongside the
    config, so it is possible to see what a strategy would have done
    without the change.
    """
    p = Path(__file__).resolve().parents[1] / "config" / "agent_params.json"
    if not p.exists():
        return {}
    try:
        data = json.loads(p.read_text())
        out = {}
        for k, v in data.items():
            if k.startswith("_") or not isinstance(v, dict):
                continue
            entry = {"_validated": bool(v.get("validated_on_holdout")),
                     "drop_tickers": v.get("drop_tickers") or [],
                     "keep_tickers": v.get("keep_tickers") or [],
                     "cells": v.get("cells") or {}}
            # Older revisions of this file stored a single strategy-level
            # config under "config". Keep reading it so a partially updated
            # file still works.
            cfg = v.get("config")
            if isinstance(cfg, dict) and cfg:
                entry["config"] = cfg
            out[k] = entry
        return out
    except Exception:
        return {}


AGENT_PARAMS = load_agent_params()


def load_arm_state() -> dict:
    p = Path(__file__).resolve().parents[1] / "config" / "exit_arm_state.json"
    if not p.exists():
        return {}
    try:
        return json.loads(p.read_text())
    except Exception:
        return {}


ARM_STATE = load_arm_state()


def resolve_exit_config(strategy: str, ticker: str = ""):
    """Return (exit_cfg, arm) for a strategy, optionally per ticker.

    The optimiser works per (strategy, ticker) cell, so the cell's own
    configuration wins when one exists. The strategy-level fallback is the
    RL exit policy, which alternates between the learned configuration and
    the book's template across the A/B arms. The arm is decided here, at
    position-open time, and frozen into the position so a trade cannot
    switch rules halfway through.
    """
    _ap = AGENT_PARAMS.get(strategy)
    if _ap and _ap.get("_validated"):
        _cell = (_ap.get("cells") or {}).get(ticker)
        if _cell:
            _cfg = {k: _cell.get(k) for k in
                    ("t2_r", "breakeven_at_r", "partial_at_r", "stop_mult",
                     "max_bars_held", "min_conf", "grade_filter", "direction",
                     "weekday_exclude", "hours")}
            return _cfg, "RL"
    from rl_arm import arm_for_strategy, ARM_CONTROL
    # The optimiser's configuration wins when it was validated on the holdout:
    # it has out-of-sample evidence. The RL exit policy only has a replay
    # estimate, so it is the fallback for agents the optimiser could not
    # validate.
    _ap = AGENT_PARAMS.get(strategy)
    if _ap and _ap.get("_validated"):
        ov = {k: _ap.get(k) for k in ("t2_r", "breakeven_at_r", "partial_at_r")
              if k in _ap}
        if ov:
            arm, _ = arm_for_strategy(strategy, overrides=EXIT_OVERRIDES,
                                     state=ARM_STATE)
            return (ov, arm) if arm != ARM_CONTROL else (None, arm)
    ov = EXIT_OVERRIDES.get(strategy)
    if not ov:
        return None, ARM_CONTROL
    arm, _reason = arm_for_strategy(strategy, overrides=EXIT_OVERRIDES,
                                     state=ARM_STATE)
    if arm == ARM_CONTROL:
        return None, arm
    return ov, arm


def calc_sl_tp(entry, atr, direction, exit_cfg=None, stop_mult=None):
    """Calculate SL/TP using 1.6x ATR stop + R-multiple targets.

    R multiples: T1=1R, T2=1.618R, T3=2.618R, T4=3.618R, T5=5R (Fib)

    `exit_cfg` is the per-strategy exit configuration learned by the RL
    iteration agent (rl_iterate.py). It may override:
      t2_r            the R multiple the position closes at
      partial_at_r    the R multiple at which half the position is taken
      breakeven_at_r  the R multiple after which the stop moves to entry
    The stop distance itself is always 1.6xATR: the RL agent tunes the
    target and the stop management, not the initial risk.
    """
    if atr <= 0 or entry <= 0:
        return None
    cfg = exit_cfg or {}
    # The stop multiple is the optimiser's largest lever: the book pins it at
    # 1.6xATR for every strategy, but the right distance depends on the
    # strategy's own volatility, and the money risked scales with it.
    if stop_mult is None:
        stop_mult = cfg.get("stop_mult")
    stop_mult = float(stop_mult) if stop_mult else 1.6
    t2_r = float(cfg.get("t2_r", 1.618))
    partial_at_r = float(cfg.get("partial_at_r", 0) or 0)
    breakeven_at_r = float(cfg.get("breakeven_at_r", 0) or 0)
    sl_dist = atr * stop_mult
    t1_r = partial_at_r if partial_at_r > 0 else 1.0
    t3_r = max(2.618, t2_r + 0.618)
    if direction in ("long", "buy", "up", "bullish", "LONG"):
        sl = entry - sl_dist
        t1 = entry + sl_dist * t1_r
        t2 = entry + sl_dist * t2_r
        t3 = entry + sl_dist * t3_r
        t4 = entry + sl_dist * 3.618
        t5 = entry + sl_dist * 5.0
    elif direction in ("short", "sell", "down", "bearish", "SHORT", "DOWN"):
        sl = entry + sl_dist
        t1 = entry - sl_dist * t1_r
        t2 = entry - sl_dist * t2_r
        t3 = entry - sl_dist * t3_r
        t4 = entry - sl_dist * 3.618
        t5 = entry - sl_dist * 5.0
    else:
        # Unknown direction — default to long but warn
        print(f"[live-scan] WARN: unknown direction '{direction}', defaulting to long")
        sl = entry - sl_dist
        t1 = entry + sl_dist * 1.0
        t2 = entry + sl_dist * 1.618
        t3 = entry + sl_dist * 2.618
        t4 = entry + sl_dist * 3.618
        t5 = entry + sl_dist * 5.0
    return {"sl": sl, "t1": t1, "t2": t2, "t3": t3, "t4": t4, "t5": t5,
            "sl_dist": sl_dist, "stop_mult": stop_mult,
            "t2_r": t2_r, "t1_r": t1_r,
            "partial_at_r": partial_at_r, "breakeven_at_r": breakeven_at_r,
            "exit_override": bool(cfg)}


def open_live_position(sig, atr):
    """Open a position from a fired live_scan signal. Returns the position dict."""
    entry = float(sig.get("last_close", 0))
    direction = sig.get("direction", "long")
    # A detector that ships its own levels (Argon Gold SOP) wins over the
    # generic 1.6xATR template, otherwise the SOP's stop cap and its
    # 1.5R target would both be silently discarded.
    _ecfg, _arm = resolve_exit_config(sig.get("strategy"), sig.get("ticker", ""))
    sl_tp = sig.get("sl_tp_preset") or calc_sl_tp(entry, atr, direction, _ecfg)
    if not sl_tp:
        return None
    sl_tp = dict(sl_tp)
    sl_tp.setdefault("t4", sl_tp.get("t3"))
    sl_tp.setdefault("t5", sl_tp.get("t3"))
    sl_tp.setdefault("sl_dist", abs(entry - sl_tp["sl"]))

    # Position sizing. The book had none: one contract, and the tracker
    # recorded the price difference as dollars, so every instrument was
    # treated as $1 per point. On MNQ a 30-point stop cost $61.50 and was
    # booked as $30; on GC a 5.8-point stop cost $585 and was booked as
    # $5.85. The average BTC trade was risking $154 against a $100 daily
    # loss envelope.
    #
    # The position is now sized so the trade risks the budget whatever
    # the instrument, and the contract multiplier travels with the
    # position so the tracker can report the real dollar result.
    _tk = sig.get("ticker", "")
    _units, _risk_usd, _why = size_position(_tk, sl_tp["sl_dist"])
    if _units is None:
        print(f"[open] SKIP {sig.get('strategy')} {_tk}: cannot size — {_why}")
        return None
    pos = {
        "signal_id": f"{sig['strategy']}|{sig['ticker']}|{sig['ts']}",
        "strategy": sig["strategy"],
        "ticker": sig["ticker"],
        "direction": direction,
        "grade": sig.get("grade", "?"),
        "entry": entry,
        "entry_time": sig["ts"],
        "atr": atr,
        "confidence": sig.get("confidence", 0),
        "reason": sig.get("reason", "")[:200],
        "sl": sl_tp["sl"],
        "t1": sl_tp["t1"],
        "t2": sl_tp["t2"],
        "t3": sl_tp["t3"],
        "t4": sl_tp["t4"],
        "t5": sl_tp["t5"],
        "sl_dist": sl_tp["sl_dist"],
        "units": round(_units, 6),
        "usd_per_point": usd_per_point(_tk),
        "risk_usd": round(_risk_usd, 2),
        "t2_r": sl_tp.get("t2_r", 1.618),
        "t1_r": sl_tp.get("t1_r", 1.0),
        "breakeven_at_r": sl_tp.get("breakeven_at_r", 0.0),
        "partial_at_r": sl_tp.get("partial_at_r", 0.0),
        "exit_arm": _arm,
        "status": "open",
    }
    # Load existing + dedupe
    if POSITIONS_FILE.exists():
        try:
            positions = json.loads(POSITIONS_FILE.read_text())
        except json.JSONDecodeError as e:
            # Corrupted positions.json (e.g., from git merge conflict markers)
            print(f"[open] positions.json corrupt: {e}")
            print(f"[open] Resetting to empty list (auto-recover)")
            try:
                POSITIONS_FILE.write_text("[]\n")
            except Exception:
                pass
            positions = []
    else:
        positions = []
    # === MULTI-LAYER DEDUP ===
    ticker = pos["ticker"]
    sig_direction = pos["direction"]
    
    # Rule 1: Same signal_id → skip
    if any(p.get("signal_id") == pos["signal_id"] for p in positions):
        return None
    
    # Rule 2: One position per ticker max
    same_ticker_open = [p for p in positions if p.get("ticker") == ticker and p.get("status") == "open"]
    if same_ticker_open:
        existing = same_ticker_open[0]
        print(f"[open] SKIP {pos['strategy']} {ticker} {sig_direction}: already have open {existing['strategy']} {existing.get('direction')} @ {existing['entry']}")
        return None
    if TRADES_FILE.exists():
        existing_trades = []
        for line in TRADES_FILE.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith(("<", "=", ">")): continue
            try: existing_trades.append(json.loads(line))
            except: pass
        if any(t.get("signal_id") == pos["signal_id"] for t in existing_trades):
            return None
    positions.append(pos)
    POSITIONS_FILE.write_text(json.dumps(positions, indent=2, default=str))
    return pos


def load_paused_strategies() -> set:
    """Strategies that are not run at all, with the reason kept next to them.

    A pause is a statement that a strategy has no measurable edge at the
    resolution the live system trades, not a permanent removal. The file
    is one edit away from putting a strategy back.

    automation/config/strategy_pause.json
      {"paused": {"Strategy-Name": "why it is paused"}}
    """
    p = Path(__file__).resolve().parents[1] / "config" / "strategy_pause.json"
    if not p.exists():
        return set()
    try:
        d = json.loads(p.read_text())
    except Exception:
        return set()
    paused = d.get("paused") if isinstance(d, dict) else None
    return set(paused) if isinstance(paused, (dict, list)) else set()


def _normalize_detector(fn_name: str, res: dict) -> tuple:
    """Normalize detector output to (present, direction, strength).

    Different detectors use different output formats. This wrapper unifies them
    to a consistent {present, direction, strength} interface so live_scan and
    the strategy supervisor can reason about them uniformly.

    Returns:
      (present: bool, direction: str, strength: int)
    """
    if not res:
        return False, "none", 0
    # B1-3in1: {present, count, best, all_signals}. This shape has to be
    # handled before the generic "present" branch below, because that branch
    # looks for a top-level "direction" — which this result does not have.
    # The generic branch therefore swallowed it and returned "none" every
    # time, so every B1-3in1 position was opened with an unusable
    # direction and stopped out immediately. The live record is 39 trades,
    # 0 wins, all at -1R, every one of them with direction "none".
    if fn_name == "b1_3in1":
        if res.get("present") and res.get("best"):
            best = res["best"]
            return True, best.get("direction", "long"), int(best.get("strength", 70))
        return False, "none", 0
    # Already in standard format (or has present with optional direction/long_candle)
    if "present" in res:
        # H-Pattern uses "long_candle" = "bullish"/"bearish" as direction
        direction = res.get("direction")
        if not direction or direction == "none":
            direction = res.get("long_candle", "none")
            if direction in ("bullish", "bearish"):
                direction = "long" if direction == "bullish" else "short"
        return (
            bool(res["present"]),
            direction or "none",
            int(res.get("strength", 70 if res["present"] else 0)),
        )
    # 50-20-pullback: {cross_type, pullback, trend, ...}
    if fn_name == "pb_5020":
        pullback_ok = res.get("pullback") == "at_ema20"
        trend = res.get("trend", "sideways")
        if pullback_ok and trend in ("up", "down"):
            return True, ("long" if trend == "up" else "short"), 65
        return False, "none", 0
    # Kell-Cycle: {reversal_extension, wedge_pop_drop, ema_crossback, base_n_break, exhaustion}
    if fn_name == "kell":
        for k, v in res.items():
            if isinstance(v, dict) and v.get("present"):
                return True, v.get("direction", "none"), 70
        return False, "none", 0
    # RSI-Div: {type, strength, ...}
    if fn_name == "rsi_div":
        sig_type = res.get("type", "none")
        if sig_type in ("bullish", "bearish"):
            return True, sig_type, int(res.get("strength", 60))
        return False, "none", 0
    # B1: {present, direction, strength, bbi, k, d, j, ...}
    if fn_name == "b1":
        if res.get("present"):
            return True, res.get("direction", "long"), int(res.get("strength", 70))
        return False, "none", 0
    # B1-3in1: {present, count, best, all_signals}
    if fn_name == "b1_3in1":
        if res.get("present") and res.get("best"):
            best = res["best"]
            return True, best.get("direction", "long"), int(best.get("strength", 70))
        return False, "none", 0
    # Unknown custom format — don't fire
    return False, "none", 0


def run_detector(name: str, cfg: dict, ticker: str, data: dict) -> dict:
    """Run one detector on one ticker. Returns detection result."""
    out = {
        "strategy": name,
        "ticker": ticker,
        "ts": datetime.now(timezone.utc).isoformat(),
    }
    try:
        if cfg["fn"] == "ocs":
            # OCS only for BTC
            if ticker != "BTC-USD":
                out["present"] = False
                out["skip"] = "BTC only"
                return out
            from ocs_btc_5m import compute_features, label_future, rolling_knn, compute_atr_series
            df = data.get("df_5m")
            if df is None or len(df) < 200:
                out["present"] = False
                out["skip"] = "insufficient data"
                return out
            feats = compute_features(df)
            labels = label_future(df["Close"], horizon=6)
            # rolling_knn(features, labels, k, min_train) has no
            # train_window parameter. The 160-bar training window is the
            # module-level TRAIN_WINDOW constant inside ocs_btc_5m.py, which
            # the function already applies. Passing it here raised
            # TypeError (unexpected keyword argument train_window) on every
            # run, so OCS-BTC-5m never produced a signal in the live path.
            # min_train=30 matches the call in ocs_btc_5m.py own main().
            knn = rolling_knn(feats, labels, k=OCS_K, min_train=30)
            # compute_signal reads atr.iloc[-1], so it needs the ATR
            # series. df["ATR"] was never assigned anywhere in live_scan, so
            # this branch raised KeyError('ATR') on every run. Use the
            # module's own helper so the two paths cannot drift apart.
            atr_series = compute_atr_series(df)
            sig = ocs_compute_signal(knn.iloc[-1], feats, df["Close"], atr_series)
            out.update(sig)
            out["present"] = sig.get("signal") in ("buy", "sell")
            return out
        # YW detectors
        df = data.get("df_5m")
        if df is None or len(df) < 20:
            out["present"] = False
            out["skip"] = "insufficient data"
            return out
        if cfg["fn"] == "h_pattern":
            res = detect_h_pattern(df, ticker=ticker)
            out["last_close"] = float(df["Close"].iloc[-1]) if not df.empty else 0
        elif cfg["fn"] == "3_pushes":
            res = detect_3_pushes(df, ticker=ticker)
            out["last_close"] = float(df["Close"].iloc[-1]) if not df.empty else 0
        elif cfg["fn"] == "two_yang":
            res = detect_two_yang_one_yin(df, ticker=ticker,
                                          body_ratio=cfg.get("args", {}).get("body_ratio", 0.3),
                                          volume_ratio=cfg.get("args", {}).get("volume_ratio", 1.2),
                                          allow_short=bool(cfg.get("args", {}).get("allow_short", False)))
            out["last_close"] = float(df["Close"].iloc[-1]) if not df.empty else 0
        elif cfg["fn"] == "rsi_div":
            # LLM-iter 2026-08-25: resample 5m → 15m
            if cfg.get("args", {}).get("resample_15m") and df is not None and len(df) >= 30:
                df_rsi = df.resample("15min").agg({
                    "Open": "first", "High": "max", "Low": "min",
                    "Close": "last", "Volume": "sum"
                }).dropna()
                _ra = cfg.get("args", {})
                res = detect_rsi_divergence(
                    df_rsi,
                    lookback=int(_ra.get("lookback", 20)),
                    ema_filter=bool(_ra.get("ema_filter", True)),
                    volume_filter=bool(_ra.get("volume_filter", True)))
            else:
                _ra = cfg.get("args", {})
                res = detect_rsi_divergence(
                    df,
                    lookback=int(_ra.get("lookback", 20)),
                    ema_filter=bool(_ra.get("ema_filter", True)),
                    volume_filter=bool(_ra.get("volume_filter", True)),
                    ticker=ticker)
            out["last_close"] = float(df["Close"].iloc[-1]) if not df.empty else 0
        elif cfg["fn"] == "pb_5020":
            # 13x4 parameter search: lookback is the window the last
            # golden/death cross is searched for (same semantics as the
            # search used). It was never passed through before, so the
            # search's lookback could not have been applied live.
            res = detect_5020_pullback(
                df,
                lookback=int(cfg.get("args", {}).get("lookback", 30)),
                ticker=ticker)
            out["last_close"] = float(df["Close"].iloc[-1]) if not df.empty else 0
        elif cfg["fn"] == "stair":
            res = detect_stair_pattern(df, ticker=ticker)
            out["last_close"] = float(df["Close"].iloc[-1]) if not df.empty else 0
        elif cfg["fn"] == "kell":
            res = detect_kell_setups(df, ticker=ticker)
            out["last_close"] = float(df["Close"].iloc[-1]) if not df.empty else 0
        elif cfg["fn"] == "b1":
            # B1 战法只跑 MNQ, MGC, BTC (右侧交易专攻 3 个标的)
            if ticker not in B1_TICKERS:
                out["present"] = False
                out["skip"] = f"B1 only runs on {B1_TICKERS}"
                return out
            from yw_indicators_b1 import detect_b1
            # B1 works best on 1h bars (BBI/KDJ less noise). Use 1h if available, else 5m.
            # j_threshold=20: relaxed from 5 (5 too strict for 24/7 BTC, 30d walk-fwd: j<5:6, j<15:9, j<30:25)
            df_b1 = data.get("df_1h") if data.get("df_1h") is not None and len(data.get("df_1h", [])) >= 30 else df
            res = detect_b1(df_b1, j_threshold=20)
            out["last_close"] = float(df_b1["Close"].iloc[-1]) if not df_b1.empty else 0
            if data.get("df_1h") is not None:
                out["tf_used"] = "1h"
        elif cfg["fn"] == "argon_gold":
            # Argon Gold SOP: M5 entry, 15M box, 1H bias. Gold instruments only.
            if ticker not in ARGON_GOLD_TICKERS:
                out["present"] = False
                out["skip"] = f"Argon-Gold is gold-only (ticker={ticker})"
                return out
            res = detect_argon_gold(df, data.get("df_1h"))
            out.update(res)
            if not out.get("present"):
                return out
            # The SOP publishes its own levels; live_scan's generic 1.6xATR
            # stop would override them, so mark it so the caller keeps ours.
            out["sl_tp_preset"] = {
                "sl": out["sl"], "t1": out["t1"],
                "t2": out["t2_close"], "t3": out["t3"],
                "sl_dist": out["sl_dist"],
            }
            out["last_close"] = out.get("last_close", 0)
        elif cfg["fn"] == "b1_3in1":
            # B1 3合1: scans MNQ + MGC + BTC, picks strongest
            from yw_indicators_b1_3in1 import detect_b1_3in1
            # j_threshold=20 (same as B1), 30d for walk-fwd
            res = detect_b1_3in1(j_threshold=20, days=30)
            out["last_close"] = float(df["Close"].iloc[-1]) if not df.empty else 0
            out["multi_asset"] = True
            out["b1_3in1_count"] = res.get("count", 0)
            out["b1_3in1_best"] = res.get("best", {}).get("ticker") if res.get("best") else None
        elif cfg["fn"] == "crt":
            df_4h = data.get("df_4h")
            if df_4h is None or len(df_4h) < 5:
                out["present"] = False
                out["skip"] = "no 4h data"
                return out
            res = detect_crt(df_4h, df,
                             max_raid_depth_pct=cfg.get("args", {}).get("max_raid_depth_pct"),
                             mss_bars=cfg.get("args", {}).get("mss_bars", 1),
                             use_last_raid=bool(cfg.get("args", {}).get("use_last_raid", False)),
                             min_crt_range_pct=cfg.get("args", {}).get("min_crt_range_pct"))
            out["last_close"] = float(df["Close"].iloc[-1]) if not df.empty else 0
        else:
            res = {"present": False, "skip": "unknown"}
        out.update(res)
        # Normalize custom detector outputs to {present, direction, strength} interface
        out["present"], out["direction"], out["strength"] = _normalize_detector(cfg["fn"], res)
    except Exception as e:
        out["err"] = f"{type(e).__name__}: {str(e)[:100]}"
        out["present"] = False
    return out


def llm_grade(strategy: str, ticker: str, detection: dict) -> dict:
    """Invoke LLM to grade the signal. Returns {grade, confidence, reason}."""
    LLM_CALL_STATS["attempts"] += 1
    if not MINIMAX_KEY:
        _llm_fail("MINIMAX_API_KEY not set")
        return {"grade": "?", "confidence": 0, "reason": "llm: MINIMAX_API_KEY not set"}
    direction = detection.get("direction", "long" if detection.get("signal") == "buy" else "short")
    # Get last close from detection or skip
    last = detection.get("last_close", 0)
    if last == 0:
        # Try to get from df
        if 'df_5m' in detection and detection['df_5m'] is not None and len(detection['df_5m']) > 0:
            last = float(detection['df_5m']['Close'].iloc[-1])
            detection['last_close'] = last
    det_summary = {k: v for k, v in detection.items() if k not in ('ts', 'df_5m', 'df_4h', 'df_1h')}
    prompt = f"""你是量化交易員。{strategy} detector on {ticker} 觸發信號。

Direction: {direction}
Last close: {last:.2f}
Detector result: {json.dumps(det_summary, default=str)[:500]}

評估呢個信號嘅 quality (A=強, B=可, C=弱, ?=noise)。
只輸出: GRADE: X | CONFIDENCE: 0-100 | REASON: 50字內

禁止 <think> 標籤。"""
    try:
        # One call, through the shared client. This used to fire a first
        # requests.post purely to read its status code, throw the body
        # away, and then make a second call through chat() — and that
        # second call passed `system=system` where no `system` variable
        # existed in scope. The NameError was caught by the outer except,
        # every signal came back with confidence 0, and the live system
        # confirmed no signals at all. It also doubled the LLM spend for
        # every candidate signal.
        content, _llm_err = chat(
            prompt,
            system="你是量化交易員。直接輸出 GRADE/CONFIDENCE/REASON。",
            max_tokens=512,
            timeout=30,
            # The grader is a fixed-shape judge - the prompt asks for
            # "GRADE: X | CONFIDENCE: n | REASON: ..." and nothing else.
            # In adaptive mode MiniMax-M3 spent ~140 reasoning tokens per
            # call before emitting the same answer (measured on this exact
            # prompt: 505 tokens/call adaptive vs 342 with thinking off),
            # and in the worst case burned the whole budget reasoning and
            # never answered at all.
            thinking="disabled",
        )
        if _llm_err:
            # Keep the full error. The old [:80] cut the body off mid-word
            # (..."error":{"type":"insufficient") and hid the actual cause.
            _llm_fail(_llm_err)
            return {"grade": "?", "confidence": 0, "reason": f"llm: {_llm_err}"}

        # Strip thinking
        if "</think>" in content:
            content = content.split("</think>")[-1].strip()
        import re
        m = re.search(r"GRADE:\s*([ABC?])\s*\|\s*CONFIDENCE:\s*(\d+)\s*\|\s*REASON:\s*(.+)", content, re.IGNORECASE)
        if m:
            LLM_CALL_STATS["success"] += 1
            return {
                "grade": m.group(1).upper(),
                "confidence": int(m.group(2)),
                "reason": m.group(3).strip()[:120],
            }
        # Fallback: try to find any GRADE letter
        gm = re.search(r"GRADE:\s*([ABC?])", content, re.IGNORECASE)
        cm = re.search(r"CONFIDENCE:\s*(\d+)", content, re.IGNORECASE)
        if gm and cm:
            LLM_CALL_STATS["success"] += 1
            return {
                "grade": gm.group(1).upper(),
                "confidence": int(cm.group(1)),
                "reason": content[:120],
            }
    except Exception as e:
        _llm_fail(f"{type(e).__name__}: {e}")
        return {"grade": "?", "confidence": 0, "reason": f"err: {type(e).__name__}: {e}"}
    _llm_fail("no parse: %s" % content[:200])
    return {"grade": "?", "confidence": 0, "reason": "no parse"}


def _resolve_grade(det: dict, cache: dict, scan_grades: dict):
    """Grade one candidate, reusing a verdict we already paid for.

    Returns (grade_data, hit, direction, cacheable).

    * hit is True when the verdict came out of the cache instead of a
      fresh LLM call - that is the whole point of the cache.
    * cacheable is False for a candidate whose direction is unknown: the
      cache key would be "strategy|ticker|unknown", which could serve a
      verdict for a different setup. Those always get a fresh call.

    Kept as a separate function so it can be tested without a network or
    an API key.
    """
    _cdir = _normalize_direction(det.get("direction", ""))
    _ckey = grade_cache.key(det.get("strategy"), det.get("ticker"), _cdir)
    _cprice = det.get("last_close")
    _cacheable = _cdir != "unknown"
    grade_data = scan_grades.get(_ckey)
    if grade_data is not None:
        # Already answered in this very scan (the same setup arrived
        # twice). One answer serves both.
        return grade_data, True, _cdir, _cacheable
    if _cacheable:
        grade_data = grade_cache.get(cache, det.get("strategy"),
                                     det.get("ticker"), _cdir, _cprice)
        if grade_data is not None:
            _age = int(max(0.0, time.time() - float(grade_data.get("ts") or 0)) // 60)
            print(f"    [cache] reuse verdict for {_ckey} (age {_age} min)")
            scan_grades[_ckey] = grade_data
            return grade_data, True, _cdir, _cacheable
    grade_data = llm_grade(det.get("strategy"), det.get("ticker"), det)
    scan_grades[_ckey] = grade_data
    return grade_data, False, _cdir, _cacheable


def send_telegram(text: str) -> int:
    """Send TG message."""
    if not TG_TOKEN or not TG_CHAT:
        return 0
    try:
        r = requests.post(
            f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage",
            json={"chat_id": TG_CHAT, "text": text[:4000], "disable_web_page_preview": True},
            timeout=15,
        )
        return r.status_code
    except Exception:
        return 0


def send_telegram_photo(photo_path: str, caption: str = "") -> int:
    """Send a photo to TG with optional caption."""
    if not TG_TOKEN or not TG_CHAT:
        return 0
    from pathlib import Path
    p = Path(photo_path)
    if not p.exists():
        return 0
    try:
        with open(p, "rb") as f:
            r = requests.post(
                f"https://api.telegram.org/bot{TG_TOKEN}/sendPhoto",
                data={"chat_id": TG_CHAT, "caption": caption[:1024]},
                files={"photo": (p.name, f, "image/png")},
                timeout=30,
            )
        return r.status_code
    except Exception as e:
        print(f"  [TG photo] Error: {e}")
        return 0


def publish_ai_trader(signal: dict) -> int:
    """Publish signal to AI-Trader. Returns HTTP code.

    Endpoint note (2026-11-03): this used to post to
    ``https://ai-trader.hkuds.hku.hk/api/signals``. That host no longer
    resolves in DNS (the whole ``hkuds.hku.hk`` domain is gone), so every
    publish silently returned 0 and no signal ever reached the AI-Trader
    side. The live endpoint is ``https://ai4trade.ai/api`` — the same one
    ``ocs_act.py`` and ``yw-publish-signal.yml`` already use.

    The payload shape follows ``ocs_act.py``: the platform expects
    ``market`` / ``title`` / ``content`` / ``symbols`` / ``tags``, not the
    flat symbol/action/confidence dict this function used to send.
    """
    if not AI_TOKEN:
        return 0
    ticker = signal.get("symbol") or "?"
    strategy = signal.get("source") or "live_scan"
    action = signal.get("action") or ""
    payload = {
        "market": "crypto" if "-" in ticker else "futures",
        "title": f"{ticker} {action.upper()} ({strategy})"[:100],
        "content": str(signal.get("reason") or "")[:1500],
        "symbols": ticker,
        "tags": ",".join(["yw-live-scan", strategy, action, ticker]),
    }
    try:
        r = requests.post(
            "https://ai4trade.ai/api/signals/strategy",
            headers={"Authorization": f"Bearer {AI_TOKEN}",
                     "Content-Type": "application/json"},
            json=payload,
            timeout=20,
        )
        if r.status_code != 200:
            print(f"  [ai-trader] HTTP {r.status_code}: {r.text[:200]}")
        return r.status_code
    except Exception as e:
        print(f"  [ai-trader] publish failed: {type(e).__name__}: {e}")
        return 0


sys.path.insert(0, str(REPO / "automation/scripts"))
import os as _os
import sys as _sys
from pathlib import Path as _Path

_SRC = str(_Path(__file__).resolve().parent.parent / "src")
if _SRC not in _sys.path:
    _sys.path.insert(0, _SRC)

from llm_client import chat  # noqa: E402
import pending_grades  # noqa: E402
import grade_cache  # noqa: E402
from contract_specs import size_position, usd_per_point  # noqa: E402
from tg_ledger import mark_sent  # noqa: E402
from audit import log_action

# Auto-generate chart for each signal
def generate_signal_chart(sig: dict) -> str:
    """Generate candlestick chart for a single signal. Returns path."""
    try:
        from signal_chart import make_chart
        from pathlib import Path
        CHARTS_DIR = REPO / "automation" / "reports" / "signal_charts"
        CHARTS_DIR.mkdir(parents=True, exist_ok=True)
        signal_id = sig.get("position_id", sig.get("signal_id", "unknown"))
        safe = signal_id.replace("|", "_").replace(":", "-").replace("/", "_")[:80]
        out = CHARTS_DIR / f"{safe}.png"
        if make_chart(sig, out):
            return str(out)
    except Exception as e:
        print(f"  [chart] Error: {e}")
    return ""

def is_strategy_allowed_now(strategy: str, ticker: str) -> bool:
    """Check if strategy is allowed to fire based on NY time.
    
    1H/15m-based strategies require RTH (09:30-16:00 ET Mon-Fri).
    """
    try:
        from zoneinfo import ZoneInfo
        NY = ZoneInfo("America/New_York")
        now_ny = datetime.now(NY)
    except ImportError:
        now_ny = datetime.now(timezone(timedelta(hours=-5)))
    
    if ticker == "BTC-USD":
        return True
    
    is_weekday = now_ny.weekday() < 5
    in_rth = is_weekday and (9 < now_ny.hour or (now_ny.hour == 9 and now_ny.minute >= 30)) and now_ny.hour < 16
    
    h1_based = {"H-Pattern", "Two-Yang", "50-20-Pullback", "3-Pushes", "Kell-Cycle"}
    if strategy in h1_based:
        return in_rth
    
    return True


def main() -> int:
    t_start = time.time()
    ts_now = datetime.now(timezone.utc).isoformat()
    print(f"[live_scan] === {ts_now} ===")
    # Step 1: Get active tickers (filter by market hours)
    active_tickers = get_active_tickers()
    if not active_tickers:
        print("[live_scan] No markets open, skipping")
        return 0
    print(f"[live_scan] Fetching {len(active_tickers)} tickers in parallel...")
    with ThreadPoolExecutor(min(4, len(active_tickers))) as pool:
        data_futs = {pool.submit(fetch_ticker_data, tk[0]): tk[0] for tk in active_tickers}
        data_map = {}
        for future in data_futs:
            ticker = data_futs[future]
            try:
                data_map[ticker] = future.result()
            except Exception as e:
                data_map[ticker] = {"ticker": ticker, "err": str(e)[:100]}
    for tk, d in data_map.items():
        n5 = d.get("n_5m", 0)
        n4 = d.get("n_4h", 0)
        print(f"  {tk}: 5m={n5} 4h={n4}")
    # Step 2: Run 9 detectors × 4 tickers = 36 in parallel
    print("[live_scan] Running detectors on active tickers...")
    paused = load_paused_strategies()
    if paused:
        print(f"  [pause] not running: {', '.join(sorted(paused))}")
    detections = []
    with ThreadPoolExecutor(max_workers=12) as pool:
        futs = []
        for ticker, _ in active_tickers:
            data = data_map[ticker]
            for name, cfg in STRATEGIES.items():
                if name in paused:
                    continue
                futs.append(pool.submit(run_detector, name, cfg, ticker, data))
        for fut in as_completed(futs):
            r = fut.result()
            detections.append(r)
    n_signals = sum(1 for d in detections if d.get("present"))
    n_errors = sum(1 for d in detections if "err" in d)
    print(f"  Total: {len(detections)} | Signals: {n_signals} | Errors: {n_errors}")

    # Log the gate state of detectors that did NOT fire. Without this, a
    # strategy that is running but permanently blocked is indistinguishable
    # from one that is not running at all. Argon-Gold in particular is
    # selective by design (15M box + M5 body breakout + 1H bias + a stop
    # width cap) and was silent for days with no indication why.
    for d in detections:
        if d.get("present") or "err" in d:
            continue
        sk = d.get("skip")
        if not sk:
            continue
        # Only the gate-blocked ones are interesting; "gold only" and
        # "insufficient data" are expected on most tickers.
        if sk in ("BTC only", "insufficient data", "no 4h data"):
            continue
        if "gold-only" in sk or "B1 only runs on" in sk:
            continue
        scenario = d.get("scenario")
        extra = f"  [scenario {scenario}]" if scenario else ""
        print(f"  [gated] {d.get('strategy','?'):15s} {d.get('ticker','?'):7s} {sk}{extra}")
    # === Step 2.5: Replay candidates a dead grader dropped earlier ===
    # 2026-12-13: an exhausted Token Plan failed every grading call and
    # each candidate was discarded on the spot with nothing recorded, so
    # the signals an outage cost were unknowable. Failed candidates are
    # now queued (Step 3 below); this is where they get a second chance.
    #
    # Two gates apply, because a replay opens a position at TODAY's
    # price rather than the one the detector saw:
    #   * age   - a five-hour-old detection is not a signal any more.
    #   * drift - if price has moved past the setup, the setup is gone.
    # Entries that pass are re-graded by the healthy LLM like any other
    # candidate, then walk every gate below unchanged.
    _pending_before = pending_grades.load(PENDING_FILE)
    _pending_keep = []
    _replay_stats = {"queued": len(_pending_before), "replayed": 0,
                     "expired": 0, "drift": 0, "kept": 0, "dedup": 0}
    if _pending_before:
        print(f"[live_scan] pending grades: {len(_pending_before)} left over from earlier scans")
        _fresh_keys = {
            (d.get("strategy"), d.get("ticker"),
             _normalize_direction(d.get("direction", "")))
            for d in detections
            if d.get("present") and not d.get("skip") and "err" not in d
        }
        for _entry in _pending_before:
            _det = dict(_entry.get("detection") or {})
            _tk = _det.get("ticker")
            _df5 = (data_map.get(_tk) or {}).get("df_5m")
            _cur = None
            if _df5 is not None and len(_df5):
                try:
                    _cur = float(_df5["Close"].iloc[-1])
                except Exception:
                    _cur = None
            try:
                _atr_now = compute_atr(_df5) if _df5 is not None and len(_df5) else 0
            except Exception:
                # A bad frame must not take down the whole scan; without an
                # ATR the drift gate still has its percentage leg.
                _atr_now = 0
            _verdict, _why = pending_grades.decide(_entry, _cur, _atr_now)
            _label = "%s %s %s" % (_det.get("strategy"), _tk,
                                   _det.get("direction", "?"))
            if _verdict == "no_data":
                _pending_keep.append(_entry)
                _replay_stats["kept"] += 1
                print(f"  [pending] keep {_label}: {_why}")
                continue
            if _verdict != "replay":
                _replay_stats[_verdict] = _replay_stats.get(_verdict, 0) + 1
                print(f"  [pending] drop {_label}: {_verdict} ({_why})")
                continue
            _key = (_det.get("strategy"), _tk,
                    _normalize_direction(_det.get("direction", "")))
            if _key in _fresh_keys:
                # The detector fired the same setup again this scan. The
                # fresh copy is better (current price, no staleness), so
                # let it win rather than opening the same trade twice.
                _replay_stats["dedup"] += 1
                print(f"  [pending] drop {_label}: detector fired it again this scan")
                continue
            # Open at the price the market is showing NOW. The drift gate
            # above already established the two are close.
            _det["last_close"] = _cur
            _det["present"] = True
            _det.setdefault("direction",
                            "long" if _det.get("signal") == "buy" else "short")
            _det["_replayed"] = True
            _det["_orig_ts"] = _entry.get("orig_ts")
            _det["_orig_price"] = _entry.get("orig_price") or _entry.get(
                "detection", {}).get("last_close")
            _det["_replay_attempts"] = _entry.get("attempts", 1)
            detections.append(_det)
            _replay_stats["replayed"] += 1
            print(f"  [pending] REPLAY {_label} @ {_cur} ({_why})")
    # Rewrite the queue with survivors only. Replayed entries leave it; if
    # the LLM fails on one of them again the grading loop re-queues it with
    # orig_ts intact, so it cannot renew its own lease by failing forever.
    if _pending_before:
        pending_grades.save(PENDING_FILE, _pending_keep)

    # Step 3: LLM grading on detector signals
    fired = []
    _enqueued = 0
    # Verdicts the LLM already paid for. A setup that stays on the chart is
    # re-detected by every scan, and the grader has no memory of the answer
    # it gave last time - so the same question was being bought over and
    # over until the Token Plan window ran dry. See
    # automation/src/grade_cache.py for the rules.
    _cache = grade_cache.prune(grade_cache.load(GRADE_CACHE_FILE))
    _cache_hits = 0
    _cache_misses = 0
    # Inside one scan the same setup can arrive twice (two detectors, or the
    # same detector on two bars). One answer serves both.
    _scan_grades = {}
    for det in detections:
        if not det.get("present"):
            continue
        if det.get("skip"):
            continue
        if "err" in det:
            continue
        # 13x4 parameter search: min_strength is a floor on the detector's
        # own strength, applied before the LLM grades the signal — the
        # same order the parameter search used. Only strategies that
        # declare it are affected (today: RSI-Div).
        _ms = STRATEGIES.get(det.get("strategy"), {}).get("min_strength")
        if _ms is not None and int(det.get("strength") or 0) < int(_ms):
            print(f"    [skip] strength {det.get('strength')} < min_strength {_ms}")
            continue
        # OCS already has vote/conf
        if det.get("strategy") == "OCS-BTC-5m":
            grade = "A" if abs(det.get("vote", 0)) >= 4 and det.get("conf", 0) >= 0.55 else "B"
            conf = int(det.get("conf", 0) * 100)
            reason = f"OCS vote={det.get('vote')} conf={det.get('conf'):.2f} layer={det.get('layer_score', 0):.2f}"
            grade_data = {"grade": grade, "confidence": conf, "reason": reason}
        else:
            # Reuse a verdict the LLM already gave for this exact setup,
            # while it is still fresh and still describes the current
            # price. A different strategy, ticker, direction or a price
            # that ran away is a different question and gets a fresh call.
            grade_data, _hit, _cdir, _cacheable = _resolve_grade(
                det, _cache, _scan_grades)
            if _hit:
                _cache_hits += 1
            elif _cacheable:
                _cache_misses += 1
            grade = grade_data["grade"]
            conf = grade_data["confidence"]
            reason = grade_data["reason"]
        # Debug log
        print(f"  [grade] {det['strategy']:15s} {det['ticker']:7s} → {grade} conf={conf} | {reason[:200]}")
        # A grading call that never produced an answer is an outage, not a
        # verdict on the signal. Queue the candidate so a later scan can
        # judge it, instead of dropping it with the rest of the noise.
        if det.get("strategy") != "OCS-BTC-5m" and _grading_failed(grade_data):
            try:
                pending_grades.enqueue(PENDING_FILE, det, reason)
                _enqueued += 1
                print(f"    [pending] queued for replay: {reason[:120]}")
            except Exception as _qe:
                print(f"    [pending] could not queue candidate: {_qe}")
            continue
        # A verdict the LLM actually gave is worth remembering: the same
        # setup is re-detected by the next scan, and buying the same answer
        # twice is exactly what drained the Token Plan window.
        if (det.get("strategy") != "OCS-BTC-5m" and _cdir != "unknown"
                and not _grading_failed(grade_data)):
            try:
                _cache = grade_cache.put(_cache, det.get("strategy"),
                                         det.get("ticker"), _cdir,
                                         det.get("last_close"),
                                         grade_data.get("grade"),
                                         grade_data.get("confidence"),
                                         grade_data.get("reason"))
            except Exception as _ce:
                print(f"    [cache] could not store verdict: {_ce}")
        # BTC amplification: boost conf by +10 (volatility bonus)
        ticker = det.get("ticker", "")
        if ticker == "BTC-USD" and BTC_FORCE_MODE:
            conf = min(100, conf + BTC_CONFIDENCE_BOOST)
            print(f"    [BTC-amplify] conf boosted to {conf}")
        # BTC uses lower threshold (more volatile market, fewer A/B signals)
        min_conf = LLM_MIN_CONF_BTC if ticker == "BTC-USD" else LLM_MIN_CONF
        if conf < min_conf:
            print(f"    [skip] conf {conf} < {min_conf} ({'BTC-mode' if ticker == 'BTC-USD' else 'normal'})")
            continue
        if grade not in ACCEPTABLE_GRADES:
            # BTC force fire: if C grade + BTC, allow it through
            if BTC_FORCE_FIRE and ticker == "BTC-USD" and grade == "C":
                print(f"    [BTC-force-fire] C-grade BTC signal accepted")
            else:
                print(f"    [skip] grade {grade} not in {ACCEPTABLE_GRADES}")
                continue
        # Accept: build signal — copy detector-specific fields so _apply_open_gates
        # can read them (CRT mss_confirm/crt_high, H-Pattern pullback_pct, etc.).
        # Without this passthrough, v3 gates couldn't see the detector's numeric
        # structure data → CRT chase gate silently never fired.
        #
        # weight (LLM auto-optimization, 2026-10-07): scales confidence so a
        # strategy the LLM has down-weighted (0.7) fires less often / needs more
        # confluence, and an up-weighted one (1.2) fires more readily. Before
        # this, weight was dead config and every LLM iteration had no effect.
        _w = STRATEGY_WEIGHT.get(det["strategy"], 1.0)
        conf = int(round(conf * _w))
        signal = {
            "strategy": det["strategy"],
            "ticker": det["ticker"],
            "grade": grade,
            "confidence": conf,
            "raw_confidence": int(conf / _w) if _w else conf,
            "weight": _w,
            "reason": reason,
            "direction": det.get("direction", "long" if det.get("signal") == "buy" else "short"),
            "last_close": det.get("last_close", 0),
            "ts": ts_now,
            # Detector raw fields (only the ones v3 gates need)
            "mss_confirm": det.get("mss_confirm"),
            "mss_price": det.get("mss_price"),
            "crt_high": det.get("crt_high"),
            "crt_low": det.get("crt_low"),
            "raid_low": det.get("raid_low"),
            "raid_high": det.get("raid_high"),
            "pullback_pct": det.get("pullback_pct"),
            "strength": det.get("strength"),
            "crt_range_pct": det.get("crt_range_pct"),
            # 50-20 Pullback detector fields (v4.1 — for Gate 2.7 EMA-distance check)
            "distance_to_ema20_pct": det.get("distance_to_ema20_pct"),
            "ema20": det.get("ema20"),
            "sma50": det.get("sma50"),
            "cross_type": det.get("cross_type"),
            "cross_bars_ago": det.get("cross_bars_ago"),
            "pullback_state": det.get("pullback"),
        }
        fired.append(signal)
        print(f"    [FIRED] {grade} {det['ticker']}")
        # Audit: Power 3 accountable for this signal
        log_action("strategy-agent", "signal", f"{det['strategy']} {det['ticker']}", grade,
                  f"conf={conf}% dir={signal.get('direction', '?')}", "Power 3 (Strategy Agent)")
    print(f"[live_scan] LLM-confirmed signals: {len(fired)}")
    # Persist the verdicts this scan bought so the next scan of the same
    # setup does not have to buy them again.
    try:
        grade_cache.save(GRADE_CACHE_FILE, _cache)
        print(f"[live_scan] grade cache saved ({len(_cache)} verdicts, "
              f"{_cache_hits} reused this scan)")
    except Exception as _se:
        print(f"[live_scan] grade cache not saved: {_se}")
    # Time-of-day filter
    filtered = []
    for sig in fired:
        strat = sig.get("strategy", "?")
        ticker = sig.get("ticker", "?")
        if not is_strategy_allowed_now(strat, ticker):
            print(f"  ⏰ SKIP {strat} {ticker}: outside RTH")
            continue
        filtered.append(sig)
    fired = filtered

    # === P0 OPEN-POSITION GATES (2026-09-16) ===
    # Hard rules that override LLM grading. See _apply_open_gates() docstring.
    pre_gate = fired
    fired, gated_out = _apply_open_gates(fired)

    # === v5: TIME-WINDOWED STAIR RE-ENTRY STACKING (2026-09-23) ===
    # Per-batch P0.5 stacking only catches same-batch dupes. The 9/21-22 evidence
    # showed Stair BTC 21:00 SL then 22:01 SL (2nd trade 87 bars / 7h later) — first
    # already hit T2 but didn't stop a second same-ticker-same-direction entry.
    # Read positions.json, block new same-(ticker,strategy,normalized_dir) if last
    # closed/closing trade on that combo was within STAIR_REENTRY_COOLDOWN_HOURS.
    #
    # v5.2 (2026-09-24): extended to 50-20 / 3-Pushes / CRT (COOLDOWN_STRATEGIES).
    # Evidence: 9/24 01:38 + 01:51 EDT — 50-20 BTC LONG × 2 conf 82+80 fired 13 min
    # apart in different batches. P0.5 didn't catch. Cooldown blocks both.
    if fired:
        try:
            if POSITIONS_FILE.exists():
                _positions_state = json.loads(POSITIONS_FILE.read_text())
            else:
                _positions_state = []
        except Exception:
            _positions_state = []
        now_dt = parse_dt_any(datetime.now(timezone.utc).isoformat())
        cd_filtered = []
        for sig in fired:
            strat = sig.get("strategy", "?")
            # Stair has its own gate in v5; v5.2 extended to 50-20/3-Pushes/CRT.
            if strat not in COOLDOWN_STRATEGIES and strat != "Stair":
                cd_filtered.append(sig)
                continue
            tk = sig.get("ticker", "")
            ndir = _normalize_direction(sig.get("direction", ""))
            cd_hours = STAIR_REENTRY_COOLDOWN_HOURS if strat == "Stair" else COOLDOWN_HOURS
            blocked = False
            for p in _positions_state:
                if p.get("strategy") != strat:
                    continue
                if p.get("ticker") != tk:
                    continue
                if _normalize_direction(p.get("direction", "")) != ndir:
                    continue
                # Look at exit_time OR entry_time
                ref_dt = parse_dt_any(p.get("exit_time")) or parse_dt_any(p.get("entry_time"))
                if ref_dt is None or now_dt is None:
                    continue
                age_h = (now_dt - ref_dt).total_seconds() / 3600.0
                if 0 <= age_h <= cd_hours:
                    sig["gate_skip"] = (
                        f"{strat} re-entry cooldown: prior {strat} {tk} {ndir} "
                        f"{'closed' if p.get('exit_time') else 'opened'} {age_h:.1f}h ago "
                        f"(cooldown {cd_hours}h); v5.2 cross-batch dedup"
                    )
                    gated_out.append(sig)
                    print(f"[gate] {strat} cooldown {tk} {ndir} last {age_h:.1f}h ago → SKIP")
                    blocked = True
                    break
            if not blocked:
                cd_filtered.append(sig)
        fired = cd_filtered
    if gated_out:
        print(f"[live_scan] 🚧 Gate-skipped {len(gated_out)} signals (logged only, no position):")
        for g in gated_out:
            print(f"    - {g['strategy']} [{g['grade']}] {g['ticker']} {g.get('direction', '?')}: {g.get('gate_skip', '?')}")
    
    for sig in fired:
        # Get ATR from the most recent data fetch
        ticker_data = data_map.get(sig["ticker"], {})
        df_5m = ticker_data.get("df_5m")
        atr = compute_atr(df_5m) if df_5m is not None and not df_5m.empty else 0
        sig["atr"] = atr
        # Optimiser parameters (backtest_optimizer.py). A strategy whose
        # configuration was validated on the holdout gets its optimised
        # ticker exclusions, confidence floor and grade filter applied here.
        # These are the levers the optimiser had the most freedom over, and
        # the ones that generalise: dropping the instruments that bled, and
        # refusing low-confidence signals.
        _ap = AGENT_PARAMS.get(sig.get("strategy"))
        _cellcfg = ((_ap or {}).get("cells") or {}).get(sig.get("ticker")) if _ap else None
        if _ap and _ap.get("_validated"):
            _drop = set(_ap.get("drop_tickers") or [])
            _keep = set(_ap.get("keep_tickers") or [])
            if (_drop and sig.get("ticker") in _drop) or \
                    (_keep and sig.get("ticker") not in _keep):
                sig["gate_skip"] = (
                    f"optimiser ticker filter: dropping {sig.get('ticker')} for "
                    f"{sig.get('strategy')} (validated on holdout)")
                print(f"[gate] {sig.get('strategy')} optimiser drops "
                      f"{sig.get('ticker')} -> SKIP")
                continue
            _mc = int((_cellcfg or _ap).get("min_conf") or 0)
            if _mc > 0:
                _raw = float(sig.get("raw_confidence") or conf)
                if _raw < _mc:
                    sig["gate_skip"] = (
                        f"optimiser confidence floor {_mc} (raw {_raw:.0f})")
                    print(f"[gate] {sig.get('strategy')} conf {_raw:.0f} < "
                          f"{_mc} -> SKIP")
                    continue
            _gf = (_cellcfg or _ap).get("grade_filter")
            if _gf == "A" and grade != "A":
                sig["gate_skip"] = "optimiser grade filter: A only"
                print(f"[gate] {sig.get('strategy')} grade {grade} -> SKIP")
                continue

        # Compute SL/TP. A detector-provided preset (Argon Gold SOP) takes
        # precedence over the generic ATR template.
        _ecfg, _arm = resolve_exit_config(sig.get("strategy"), sig.get("ticker", ""))
        _ap2 = AGENT_PARAMS.get(sig.get("strategy"))
        if _ap2 and _ap2.get("_validated") and not _ecfg:
            # Fallback for a strategy with no per-cell entry: the strategy
            # level exit configuration.
            _ecfg = {k: _ap2.get(k) for k in
                     ("t2_r", "breakeven_at_r", "partial_at_r", "stop_mult")
                     if k in _ap2}
        sl_tp = sig.get("sl_tp_preset") or calc_sl_tp(
            sig.get("last_close", 0), atr, sig.get("direction", "long"), _ecfg)
        sig["exit_arm"] = _arm
        if sl_tp:
            sig.update(sl_tp)
        # Open position (DEDUPED)
        pos = open_live_position(sig, atr) if atr > 0 else None
        if pos:
            sig["position_id"] = pos["signal_id"]
            print(f"  ✓ Opened position: {pos['signal_id'][:30]} @ {pos['entry']:.2f}")
        else:
            sig["position_id"] = None
            print(f"  ⚠️ Position not opened (atr={atr} or duplicate)")
        # === RL bandit shadow (observation only) ===
        # Records what a contextual bandit would have done with this
        # signal and what the paper result was. It never changes what
        # the live system trades: the position above was already
        # decided by the gates, and nothing below reads the shadow's
        # decision. The ledger lives in automation/rl_bandit_shadow/live/.
        try:
            import live_shadow
            _shadow = live_shadow.record_signal(
                sig=sig, atr=atr, sl_tp=sl_tp, df_5m=df_5m,
                source="live_scan", opened=bool(pos))
            if _shadow:
                _d = _shadow.get("decision") or {}
                print(f"  [shadow] arm={_shadow.get('arm')} "
                      f"take={_d.get('take')} policy={_d.get('policy')} "
                      f"accounts={_shadow.get('n_accounts')}")
        except Exception as e:
            # A shadow failure must never take the live scan down with
            # it. The scan is the product; the shadow is the observer.
            print(f"  [shadow] skipped: {type(e).__name__}: {str(e)[:120]}")
        # Build TG with SL/TP
        emoji = "🟢" if sig["grade"] == "A" else "🟡"
        msg = f"""{emoji} <b>{sig['strategy']}</b> [{sig['grade']}] {sig['ticker']}

💰 Last: ${sig['last_close']:,.2f}
📊 Conf: {sig['confidence']}
🎯 Dir: {sig['direction']}
💬 {sig['reason']}"""
        if sl_tp:
            msg += f"""

<b>Risk Plan</b> (1.6×ATR stop, T2 close mode):
• SL: ${sl_tp['sl']:,.2f} (close if hit)
• T2 (1.618R): ${sl_tp['t2']:,.2f} 🎯 close target
• T3-T5: ${sl_tp['t3']:,.2f} / ${sl_tp['t4']:,.2f} / ${sl_tp['t5']:,.2f} (runner if T2 missed)"""
        if pos:
            msg += "\n\n✅ Position opened (auto-track)"
        msg += f"""

⏰ {to_ny_time(sig['ts'])} (NY)"""
        tg_code = send_telegram(msg)
        ai_code = publish_ai_trader({
            "symbol": sig["ticker"],
            "action": sig["direction"],
            "confidence": sig["confidence"] / 100,
            "reason": f"{sig['strategy']} [{sig['grade']}]: {sig['reason']}",
            "source": "live_scan",
        })
        sig["tg_code"] = tg_code
        sig["ai_code"] = ai_code
        with SIGNALS_FILE.open("a") as f:
            f.write(json.dumps(sig, default=str) + "\n")
        # Auto-generate chart for this signal
        chart_path = generate_signal_chart(sig)
        if chart_path:
            sig["chart_path"] = chart_path
            # Send chart as photo to TG
            chart_caption = f"📊 {sig['strategy']} [{sig['grade']}] {sig['ticker']} {sig['direction']} | Entry ${sig.get('last_close', 0):,.2f}"
            photo_code = send_telegram_photo(chart_path, chart_caption)
            if photo_code == 200:
                # tech_analyst runs every fifteen minutes and would post this
                # same chart again for every signal inside its two-hour
                # window. The ledger is how the two of them agree that a
                # chart goes out once.
                mark_sent(chart_path)
            print(f"  ✓ {sig['strategy']} {sig['ticker']} [{sig['grade']}] TG={tg_code} AI={ai_code} CHART={chart_path} PHOTO={photo_code}")
        else:
            print(f"  ✓ {sig['strategy']} {sig['ticker']} [{sig['grade']}] TG={tg_code} AI={ai_code}")

    # === Step 4.5: Log gated-out signals to signals.jsonl (for LLM data only) ===
    if gated_out:
        with SIGNALS_FILE.open("a") as f:
            for g in gated_out:
                # Mark these so dashboard/strategy_ranking can distinguish "actually fired"
                # from "LLM-graded but gate-skipped" without polluting open-position metrics.
                g["gate_blocked"] = True
                g["position_opened"] = False
                f.write(json.dumps(g, default=str) + "\n")
        print(f"[live_scan] ✓ {len(gated_out)} gated signals logged to signals.jsonl (gate_blocked=True)")

    # Step 5: Heartbeat
    heartbeat = {
        "timestamp": ts_now,
        # Detector results only; replayed candidates are counted under
        # "pending" so this stays comparable with earlier days.
        "n_detections": len(detections) - _replay_stats["replayed"],
        "n_signals": n_signals,
        "n_errors": n_errors,
        "n_fired": len(fired),
        "n_gated": len(gated_out) if 'gated_out' in locals() else 0,
        "n_pre_gate": len(pre_gate) if 'pre_gate' in locals() else 0,
        "circuit_breaker": _read_circuit_breaker(),
        "elapsed_sec": round(time.time() - t_start, 1),
        "tickers": list(data_map.keys()),
        # LLM health, so a dead grader is visible in the state file and not
        # just in the CI log. n_signals=0 with llm.ok=false means 'the
        # grader was dead', NOT 'the market was quiet'.
        "llm": {
            "attempts": LLM_CALL_STATS["attempts"],
            "success": LLM_CALL_STATS["success"],
            "failures": LLM_CALL_STATS["failures"],
            "ok": LLM_CALL_STATS["failures"] == 0,
            "last_error": LLM_CALL_STATS["errors"][0] if LLM_CALL_STATS["errors"] else "",
            # How many verdicts were reused instead of bought again. The
            # difference between these two numbers is what the cache saved.
            "cache_hits": _cache_hits,
            "cache_misses": _cache_misses,
            "cache_entries": len(_cache),
        },
        # Candidates the grader could not judge, and what happened to the
        # ones carried over from earlier scans. n_enqueued > 0 with
        # n_replayed == 0 means this scan lost signals to an outage;
        # n_expired says how many were too old to save.
        "pending": {
            "enqueued": _enqueued,
            "carried_in": _replay_stats["queued"],
            "replayed": _replay_stats["replayed"],
            "expired": _replay_stats["expired"],
            "drift": _replay_stats["drift"],
            "kept": _replay_stats["kept"],
            "dedup": _replay_stats["dedup"],
            "still_queued": len(_pending_keep),
        },
    }
    HEARTBEAT_FILE.write_text(json.dumps(heartbeat, indent=2, default=str))
    print(f"[live_scan] ✓ Heartbeat saved ({heartbeat['elapsed_sec']}s)")

    # Fail loudly when the grader is dead. The state file is already
    # written, so the workflow can still commit the heartbeat (its commit
    # step runs with `if: always()`), but the job goes red instead of
    # reporting a cheerful zero-signal run.
    _rc = llm_health_gate()
    if _rc:
        print("[live_scan] ✗ LLM grading unavailable - exiting %s so CI reports the failure instead of a silent zero-signal run" % _rc)
    return _rc


if __name__ == "__main__":
    sys.exit(main())
