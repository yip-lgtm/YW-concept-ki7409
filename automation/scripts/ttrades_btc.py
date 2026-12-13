#!/usr/bin/env python3
"""ttrades_btc — 5th Power: TTrades ICT Fractal Model on BTC (per docs/17).

v2 corrections (after user review of v1):
- CISD scoped to consecutive bullish/bearish series only
- C3 Closure fallback when C2 didn't return to C1
- C2 wick EQ respect check (price on correct side of EQ)
- Weekly profile is LABEL only, never hard-gate
  - classic_expansion only valid on/after Thu
  - Tue/Wed: 'early_week' label, doesn't block
- SL = C2 swing + 0.15×ATR buffer (not 1.6×ATR)
- Daily profile check: London expanded → skip NY
- Manipulation -2 / -4 projection targets
- Position sizing: $617.50 / risk_per_unit = units
"""
from __future__ import annotations
import os, sys, json, requests
try:  # the token may have been rotated; the file wins over the env
    from tg_token import get_token as _tg_token
except ImportError:  # not running from the scripts directory
    def _tg_token() -> str:
        return os.environ.get("TELEGRAM_BOT_TOKEN", "")
import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timezone, timedelta
try:
    from zoneinfo import ZoneInfo
    NY_TZ = ZoneInfo("America/New_York")
except ImportError:
    NY_TZ = timezone(timedelta(hours=-5))

def to_ny_time() -> str:
    """Current NY time as ISO string."""
    return datetime.now(NY_TZ).isoformat()
from pathlib import Path

def _find_repo() -> Path:
    """Locate the repo root without hard-coding one machine's path.

    GITHUB_WORKSPACE wins, because that is where CI checks the repo out.
    Otherwise walk up from this file until a directory containing
    "automation" is found, so any clone or worktree works.
    """
    if "GITHUB_WORKSPACE" in os.environ:
        return Path(os.environ["GITHUB_WORKSPACE"])
    for _parent in Path(__file__).resolve().parents:
        if (_parent / "automation").is_dir():
            return _parent
    return Path("/workspace/YW-concept-ki7409")


REPO = _find_repo()

HKT = timezone(timedelta(hours=8))

TG_CHAT = os.environ.get("TELEGRAM_CHAT_ID", "")

TICKER = os.environ.get("TTRADES_TICKER", "BTC-USD")
# Multi-ticker runners set TTRADES_TICKER per invocation, so the whole file
# is now ticker-agnostic. Default stays BTC-USD so existing callers, the
# latest.json consumer, and the TG message format are unaffected.
IS_CRYPTO = TICKER in ("BTC-USD", "BTC=F", "ETH-USD")
ACCOUNT_SIZE = 247_000
RISK_PCT = 0.0025
RISK_AMOUNT = ACCOUNT_SIZE * RISK_PCT  # $617.50

# v5 — TTrades position size cap (2026-09-23 user directive on 9/21-22 trades)
# User evidence: TTrades BTC 0.75 BTC / $64k notional — "若真開, 一組 SL 就唔係種田"
# Cap so a single SL can't wreck the daily $100 envelope:
#   - max 0.5 BTC units (~half micro)
#   - max $43k notional (against $86k BTC ≈ 0.5 BTC anyway)
# Tight stop = smaller units naturally; this cap stops the wide-stop oversized cases.
TTRADES_MAX_UNITS_BTC = 0.5
TTRADES_MAX_NOTIONAL_USD = 43_000

SIGNAL_DIR = REPO / "automation" / "reports" / "ttrades_btc"
SIGNAL_DIR.mkdir(parents=True, exist_ok=True)

# TG dedup (2026-10-09). An actionable setup can stay actionable across several
# 15-minute cycles. Without a record of what has already been announced, the
# same trade is pushed to Telegram every cycle until the stop or target is
# hit. Entries are pruned once older than 7 days.
TG_SENT_FILE = SIGNAL_DIR / "tg_sent.json"


def _load_tg_sent() -> set:
    if not TG_SENT_FILE.exists():
        return set()
    try:
        return set(json.loads(TG_SENT_FILE.read_text()))
    except Exception:
        return set()


def _save_tg_sent(sent: set):
    try:
        keep = sorted(sent)[-200:]
        TG_SENT_FILE.write_text(json.dumps(keep, indent=0))
    except Exception:
        pass
def _out_paths(ticker: str):
    """Per-ticker output files so MNQ / MGC / BTC do not overwrite each other."""
    slug = ticker.replace("=", "").replace("-", "").replace("^", "")
    return (SIGNAL_DIR / f"latest_{slug}.json",
            SIGNAL_DIR / f"signals_{slug}.jsonl")

SIGNAL_FILE, LOG_FILE = _out_paths(TICKER)


def fetch_ohlcv(symbol, interval, period="60d"):
    try:
        df = yf.download(symbol, period=period, interval=interval, progress=False, auto_adjust=True)
        if df.empty: return df
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = [c[0] for c in df.columns]
        return df
    except Exception as e:
        print(f"  ✗ yfinance: {e}")
        return pd.DataFrame()


def detect_c2_closure(df):
    """H4 C2 Closure: sweep C1 extreme + close back inside."""
    if len(df) < 3: return None
    c1, c2, c3 = df.iloc[-3], df.iloc[-2], df.iloc[-1]
    
    if c2['High'] > c1['High'] and c2['Close'] < c1['High']:
        eq = (float(c2['High']) + float(c2['Low'])) / 2
        return {"type": "c2_closure", "side": "bearish",
                "c2_high": float(c2['High']), "c2_low": float(c2['Low']),
                "c2_close": float(c2['Close']), "c2_eq": eq,
                "c3_close": float(c3['Close']),
                "swing_level": float(c2['High']), "direction": "short"}
    if c2['Low'] < c1['Low'] and c2['Close'] > c1['Low']:
        eq = (float(c2['High']) + float(c2['Low'])) / 2
        return {"type": "c2_closure", "side": "bullish",
                "c2_high": float(c2['High']), "c2_low": float(c2['Low']),
                "c2_close": float(c2['Close']), "c2_eq": eq,
                "c3_close": float(c3['Close']),
                "swing_level": float(c2['Low']), "direction": "long"}
    return None


def detect_c3_closure(df):
    """H4 C3 Closure fallback: C2 didn't return, C3 strong body confirms."""
    if len(df) < 4: return None
    c1, c2, c3, c4 = df.iloc[-4], df.iloc[-3], df.iloc[-2], df.iloc[-1]
    
    c3_body = abs(float(c3['Close']) - float(c3['Open']))
    c3_range = float(c3['High']) - float(c3['Low'])
    if c3_range <= 0 or c3_body / c3_range < 0.55:
        return None
    
    if c2['High'] > c1['High'] and c2['Close'] >= c1['High'] and c3['Close'] < c3['Open']:
        eq = (float(c2['High']) + float(c2['Low'])) / 2
        return {"type": "c3_closure", "side": "bearish",
                "c2_high": float(c2['High']), "c2_eq": eq,
                "c4_close": float(c4['Close']),
                "swing_level": float(c2['High']), "direction": "short"}
    if c2['Low'] < c1['Low'] and c2['Close'] <= c1['Low'] and c3['Close'] > c3['Open']:
        eq = (float(c2['High']) + float(c2['Low'])) / 2
        return {"type": "c3_closure", "side": "bullish",
                "c2_low": float(c2['Low']), "c2_eq": eq,
                "c4_close": float(c4['Close']),
                "swing_level": float(c2['Low']), "direction": "long"}
    return None


def _consecutive_series(ltf_df, max_lookback=8):
    """Group consecutive bullish/bearish candles. Return list of (dir, start, end)."""
    series = []
    current_dir = None
    start = None
    for i, (_, row) in enumerate(ltf_df.tail(max_lookback).iterrows()):
        if row['Close'] > row['Open']: d = "bull"
        elif row['Close'] < row['Open']: d = "bear"
        else: continue
        if d != current_dir:
            if current_dir is not None:
                series.append((current_dir, start, i - 1))
            current_dir = d
            start = i
    if current_dir is not None:
        series.append((current_dir, start, max_lookback - 1))
    return series


def check_cisd(ltf_df, direction):
    """M15 CISD: close breaks opposing series' extreme open (scoped to last series)."""
    if len(ltf_df) < 5:
        return {"confirmed": False, "reason": "insufficient"}
    
    series = _consecutive_series(ltf_df)
    if not series:
        return {"confirmed": False, "reason": "no series"}
    
    last_close = float(ltf_df['Close'].iloc[-1])
    target_dir = "bull" if direction == "short" else "bear"
    opposing = [(d, s, e) for d, s, e in series if d == target_dir]
    
    if not opposing:
        return {"confirmed": False, "reason": f"no {target_dir} series to break"}
    
    d, s, e = opposing[-1]
    series_opens = [float(ltf_df['Open'].iloc[i]) for i in range(s, e + 1)]
    extreme = min(series_opens) if direction == "short" else max(series_opens)
    confirmed = (last_close < extreme) if direction == "short" else (last_close > extreme)
    
    return {
        "confirmed": confirmed,
        "opposing_open": extreme,
        "series_length": e - s + 1,
        "last_close": last_close,
        "reason": f"cisd_{direction}" if confirmed else "no break",
    }


def check_eq_respect(swing, ltf_df):
    """Price must respect C2 wick EQ (be on correct side)."""
    eq = swing.get("c2_eq")
    if eq is None or len(ltf_df) < 1: return False
    last = float(ltf_df['Close'].iloc[-1])
    if swing["direction"] == "short":
        return last <= eq
    return last >= eq


def check_d1_trend(daily_df, direction):
    """D1 trend filter: only take signals aligned with D1 trend.
    
    Uses D1 EMA50 as trend proxy.
    LONG: D1 close > D1 EMA50 (uptrend)
    SHORT: D1 close < D1 EMA50 (downtrend)
    """
    if len(daily_df) < 60:
        return {"aligned": False, "trend": "unknown", "reason": "insufficient daily data"}
    
    d1_close = float(daily_df['Close'].iloc[-1])
    d1_ema50 = float(daily_df['Close'].ewm(span=50, adjust=False).mean().iloc[-1])
    d1_ema20 = float(daily_df['Close'].ewm(span=20, adjust=False).mean().iloc[-1])
    
    if d1_close > d1_ema50 and d1_ema20 > d1_ema50:
        trend = "uptrend"
    elif d1_close < d1_ema50 and d1_ema20 < d1_ema50:
        trend = "downtrend"
    else:
        trend = "ranging"
    
    if direction == "long":
        aligned = trend == "uptrend"
    else:
        aligned = trend == "downtrend"
    
    return {
        "aligned": aligned,
        "trend": trend,
        "d1_close": d1_close,
        "d1_ema50": d1_ema50,
        "d1_ema20": d1_ema20,
        "reason": f"D1 {trend}" + ("" if aligned else " (counter-trend)"),
    }


def label_weekly_profile(weekly_df):
    """Label-only weekly profile. Never hard-gate.
    
    Tightened rules per docs/17:
    - Tue/Wed: 'early_week' (too early to label, doesn't block)
    - midweek_reversal: Wed only (Mon-Tue against weekly open)
    - thursday_counter / consolidation_reversal: Thu+
    - classic_expansion: Fri only (Mon-Thu trend + Fri reversal)
    """
    weekday = datetime.now(HKT).weekday()
    label = {"profile": "unknown", "valid_for_signal": True, "notes": ""}
    
    if weekday < 2:
        label["profile"] = "early_week"
        label["notes"] = f"day {weekday+1} - too early, not blocking"
        return label
    
    if len(weekly_df) < 5:
        return label
    
    weekly_open = float(weekly_df['Open'].iloc[-1])
    if weekly_open == 0:
        return label
    
    # Get this week's daily closes up to today
    n_days = weekday + 1
    this_week_closes = [float(weekly_df['Close'].iloc[-n_days + i]) for i in range(n_days)]
    
    if weekday == 2 and n_days >= 3:
        if this_week_closes[0] < weekly_open and this_week_closes[1] < weekly_open:
            label["profile"] = "midweek_reversal"
            return label
    
    if weekday >= 3 and n_days >= 4:
        same_dir = sum(1 for c in this_week_closes[:3] if c < weekly_open)
        if same_dir >= 3:
            label["profile"] = "thursday_counter"
            return label
        if weekday == 4 and same_dir >= 3:
            label["profile"] = "classic_expansion"
            label["notes"] = "Fri potential reversal (20-50% range)"
            return label
        # consolidation
        ranges = [abs(float(weekly_df['High'].iloc[-n_days + i]) - float(weekly_df['Low'].iloc[-n_days + i]))
                  for i in range(min(3, n_days))]
        avg_range = sum(ranges) / len(ranges) if ranges else 0
        if avg_range > 0 and all(r < avg_range * 1.2 for r in ranges):
            label["profile"] = "consolidation_reversal"
            return label
    
    return label


def check_daily_profile(h1_df):
    """Lightweight: if London already expanded (range > 2× ATR), skip NY."""
    if len(h1_df) < 8:
        return {"london_expanded": False, "skip_ny": False}
    
    recent = h1_df.tail(16)
    try:
        london_bars = recent[recent.index.hour.isin(range(8, 16))]
    except Exception:
        return {"london_expanded": False, "skip_ny": False}
    
    if len(london_bars) < 3:
        return {"london_expanded": False, "skip_ny": False}
    
    london_range = float(london_bars['High'].max()) - float(london_bars['Low'].min())
    recent_atr = float((recent['High'] - recent['Low']).mean())
    expanded = london_range > recent_atr * 2
    
    return {
        "london_expanded": expanded,
        "london_range": london_range,
        "skip_ny": expanded,
    }


def calculate_trade_levels(swing, atr):
    """SL = C2 swing + 0.15×ATR. T1=1R, T2=1.6R, T3=2.6R. -2/-4 projection."""
    swing_level = swing["swing_level"]
    last_close = swing.get("c3_close") or swing.get("c4_close")
    if last_close is None: return None
    
    buffer = atr * 0.15
    if swing["direction"] == "short":
        sl = swing_level + buffer
        risk = sl - last_close
    else:
        sl = swing_level - buffer
        risk = last_close - sl
    
    if risk <= 0: return None
    
    sign = -1 if swing["direction"] == "short" else 1
    entry = last_close
    t1 = entry + sign * risk * 1.0
    t2_close = entry + sign * risk * 1.6
    t3 = entry + sign * risk * 2.6
    t4 = entry + sign * risk * 3.6
    t5 = entry + sign * risk * 5.0
    
    # Manipulation projection
    if swing["direction"] == "short":
        pivot = swing.get("c2_high", swing_level)
        proj_neg2 = entry - (pivot - entry) * 1.0
        proj_neg4 = entry - (pivot - entry) * 2.0
    else:
        pivot = swing.get("c2_low", swing_level)
        proj_neg2 = entry + (entry - pivot) * 1.0
        proj_neg4 = entry + (entry - pivot) * 2.0
    
    units = RISK_AMOUNT / risk

    # v5 size cap: hard floor on either dimension so a single SL won't blow the
    # daily $100 envelope. If risk is small (tight SL), units naturally stay below
    # cap; this catches the wide-stop cases where risk_per_unit is also small
    # (e.g. SL 0.7% → units 0.75 BTC at $617 risk). We scale risk up instead of
    # scaling units down so the trade fires at a sensible position size.
    if units > TTRADES_MAX_UNITS_BTC or units * entry > TTRADES_MAX_NOTIONAL_USD:
        # Pick the binding constraint
        cap_by_units = TTRADES_MAX_UNITS_BTC
        cap_by_notional = TTRADES_MAX_NOTIONAL_USD / entry if entry > 0 else cap_by_units
        new_units = min(cap_by_units, cap_by_notional)
        # Recompute effective risk needed to fit new_units within RISK_AMOUNT
        # (we keep risk_per_unit fixed; reducing units reduces $ risk proportionally)
        eff_risk = new_units * risk
        # mark down — caller can decide whether to fire with smaller size or skip
        units = new_units

    return {
        "entry": entry, "sl": sl,
        "t1": t1, "t2_close": t2_close, "t3": t3, "t4": t4, "t5": t5,
        "risk_per_unit": risk, "units": units, "notional": units * entry,
        "manipulation_pivot": pivot,
        "projection_neg2": proj_neg2, "projection_neg4": proj_neg4,
        "sl_buffer_atr": buffer,
    }


def check_paper_mode() -> tuple:
    """Check if TTrades should run in paper mode (no real entries).
    
    Paper mode rules:
    - Until we have 10+ closed paper trades
    - AND win rate >= 50% over those 10
    - AND profit factor >= 1.0
    
    This protects real capital during validation phase.
    """
    paper_log = SIGNAL_DIR / "paper_trades.jsonl"
    if not paper_log.exists():
        return True, "no paper trade history (default paper)"
    
    try:
        with paper_log.open() as f:
            trades = [json.loads(l) for l in f if l.strip()]
    except Exception:
        return True, "paper log parse error"
    
    n_closed = len([t for t in trades if t.get("status") == "closed"])
    if n_closed < 10:
        return True, f"only {n_closed}/10 closed paper trades"
    
    wins = [t for t in trades if t.get("R_multiple", 0) > 0]
    wr = len(wins) / n_closed * 100 if n_closed > 0 else 0
    total_R = sum(t.get("R_multiple", 0) for t in trades)
    gross_win = sum(t.get("R_multiple", 0) for t in wins)
    gross_loss = abs(sum(t.get("R_multiple", 0) for t in trades if t.get("R_multiple", 0) < 0))
    pf = gross_win / gross_loss if gross_loss > 0 else 0
    
    if wr < 50:
        return True, f"WR {wr:.1f}% < 50%"
    if pf < 1.0:
        return True, f"PF {pf:.2f} < 1.0"
    
    return False, f"validated: {n_closed} trades, WR {wr:.1f}%, PF {pf:.2f}"


def main(ticker: str | None = None):
    global TICKER, SIGNAL_FILE, LOG_FILE, IS_CRYPTO
    if ticker:
        TICKER = ticker
        IS_CRYPTO = ticker in ("BTC-USD", "BTC=F", "ETH-USD")
        SIGNAL_FILE, LOG_FILE = _out_paths(ticker)
    print(f"[ttrades-btc] === {datetime.now(HKT).strftime('%Y-%m-%d %H:%M:%S HKT')} {TICKER} ===")

    # Market hours (2026-10-09, multi-ticker): crypto is 24/7 but MNQ/MGC are
    # CME futures. Without this guard the last session's bars would be scanned
    # again all weekend and emit phantom signals.
    if not IS_CRYPTO:
        try:
            from zoneinfo import ZoneInfo
            _ny = datetime.now(ZoneInfo("America/New_York"))
        except Exception:
            _ny = datetime.now(timezone(timedelta(hours=-4)))
        _wd, _hr = _ny.weekday(), _ny.hour          # 0=Mon .. 5=Sat
        _closed = (_wd == 5 or _wd == 6
                   or (_wd == 0 and _hr < 18)
                   or (_wd == 4 and _hr >= 17))
        if _closed:
            print(f"  [skip] {_ny.strftime('%a %H:%M')} ET — futures closed")
            return 0

    weekday = datetime.now(HKT).weekday()
    
    if weekday == 0:
        print("  [skip] Monday (OSOK rule)")
        SIGNAL_FILE.write_text(json.dumps({
            "ts": to_ny_time(), "ticker": TICKER,
            "actionable": False, "reason": "Monday skip (OSOK rule)",
            "account_size": ACCOUNT_SIZE, "risk_amount": RISK_AMOUNT,
        }, indent=2, default=str))
        return 0
    
    print("  [data] Fetching multi-TF...")
    h1 = fetch_ohlcv(TICKER, "1h", "30d")
    m15 = fetch_ohlcv(TICKER, "15m", "7d")
    weekly = fetch_ohlcv(TICKER, "1wk", "1y")
    
    if h1.empty or m15.empty:
        print("  ✗ No data"); return 0
    
    # Resample H1 to H4
    h4 = h1.resample("4h").agg({
        "Open": "first", "High": "max", "Low": "min", "Close": "last"
    }).dropna()
    
    # Step 1: C2 Closure or C3 Closure fallback
    print("  [step1] H4 swing detection...")
    swing = detect_c2_closure(h4)
    swing_type = "C2"
    if swing is None:
        swing = detect_c3_closure(h4)
        swing_type = "C3"
    if swing is None:
        print("  [step1] No H4 C2/C3 closure")
        SIGNAL_FILE.write_text(json.dumps({
            "ts": to_ny_time(), "ticker": TICKER,
            "actionable": False, "reason": f"no H4 {swing_type} closure (Fractal quiet)",
            "weekly_profile": label_weekly_profile(weekly),
            "account_size": ACCOUNT_SIZE, "risk_amount": RISK_AMOUNT,
        }, indent=2, default=str))
        return 0
    print(f"  [step1] H4 {swing_type}: {swing['side']} @ swing ${swing['swing_level']:.2f}")
    
    # Step 2: CISD (scoped to last series)
    print(f"  [step2] M15 CISD ({swing['direction']})...")
    cisd = check_cisd(m15, swing["direction"])
    print(f"  [step2] CISD: {'✓' if cisd['confirmed'] else '✗'} ({cisd.get('reason')})")
    
    # Step 3: EQ respect
    eq_ok = check_eq_respect(swing, m15)
    print(f"  [step3] EQ respect (EQ=${swing.get('c2_eq', 0):.2f}): {'✓' if eq_ok else '✗'}")
    
    # Step 4: Weekly label (not gate)
    weekly_label = label_weekly_profile(weekly)
    
    # Step 4b: D1 trend filter (B from backtest review) - hard gate
    # Use 2y period to ensure 60+ daily bars (EMA50 needs warmup)
    daily_df = fetch_ohlcv(TICKER, "1d", "2y")
    d1_trend = check_d1_trend(daily_df, swing["direction"])
    print(f"  [step4b] D1 trend: {d1_trend['trend']} (aligned={d1_trend['aligned']})")
    print(f"  [step4] Weekly: {weekly_label['profile']}")
    
    # Step 5: Daily profile (skip NY if London expanded)
    daily_profile = check_daily_profile(h1)
    print(f"  [step5] London expanded: {daily_profile.get('london_expanded')}, skip_ny: {daily_profile.get('skip_ny')}")
    
    # Build signal
    signal = {
        "ts": to_ny_time(),
        "ticker": TICKER,
        "strategy": "TTrades-Fractal",
        "swing_type": swing_type,
        "side": swing["side"],
        "swing": swing,
        "cisd": cisd,
        "eq_respected": eq_ok,
        "d1_trend": d1_trend,
        "weekly_profile": weekly_label,
        "daily_profile": daily_profile,
        "account_size": ACCOUNT_SIZE,
        "risk_pct": RISK_PCT,
        "risk_amount": RISK_AMOUNT,
    }
    
    # Actionable: CISD + EQ + D1 trend aligned + not London-expanded
    if (cisd["confirmed"] and eq_ok and d1_trend["aligned"] 
        and not daily_profile.get("skip_ny", False)):
        atr_vals = (h1['High'].tail(14) - h1['Low'].tail(14))
        atr = float(atr_vals.mean()) if len(atr_vals) > 0 else 0
        
        if atr > 0:
            levels = calculate_trade_levels(swing, atr)
            if levels:
                signal.update(levels)
                signal["actionable"] = True
                signal["direction"] = swing["direction"]
                if swing_type == "C2" and weekly_label["profile"] in ("midweek_reversal", "consolidation_reversal"):
                    signal["grade"] = "A"; signal["confidence"] = 85
                else:
                    signal["grade"] = "B"; signal["confidence"] = 72
                signal["reason"] = (
                    f"TTrades Fractal: H4 {swing_type} closure ({swing['side']}) + "
                    f"M15 CISD ({cisd['series_length']}-bar series) + EQ respected"
                )
                print(f"  ✓ {signal['direction'].upper()} @ ${levels['entry']:.2f}")
                print(f"  ✓ SL ${levels['sl']:.2f} (C2 + 0.15×ATR)")
                print(f"  ✓ T2 CLOSE ${levels['t2_close']:.2f} (1.6R)")
            else:
                signal["actionable"] = False
                signal["reason"] = "levels calc failed"
        else:
            signal["actionable"] = False
            signal["reason"] = "no ATR"
    else:
        signal["actionable"] = False
        reasons = []
        if not cisd["confirmed"]: reasons.append("CISD not confirmed")
        if not eq_ok: reasons.append("EQ not respected")
        if not d1_trend["aligned"]: reasons.append(f"D1 counter-trend ({d1_trend['trend']})")
        if daily_profile.get("skip_ny", False): reasons.append("London expanded (skip NY)")
        signal["reason"] = "; ".join(reasons) if reasons else "no trigger"
    
    # Step 6: Paper trade gate (D from backtest review)
    # Until 10+ trades with WR > 50%, all are paper (no real entry)
    paper_mode, paper_reason = check_paper_mode()
    signal["paper_mode"] = paper_mode
    if paper_mode:
        signal["trade_mode"] = "paper"
        signal["paper_reason"] = paper_reason
    else:
        signal["trade_mode"] = "live"
    
    # === RL bandit shadow (observation only) ===
    # TTrades is one of the five strategies with no backtest data in the
    # prototype's trade log, so the live ledger is the only place its
    # numbers can come from. The shadow never changes what TTrades
    # trades; it only records what a bandit would have done.
    try:
        _src = str(Path(__file__).resolve().parent.parent / "src")
        if _src not in sys.path:
            sys.path.insert(0, _src)
        import live_shadow
        if signal.get("actionable") and signal.get("entry"):
            _entry = float(signal.get("entry") or 0.0)
            _sl = float(signal.get("sl") or 0.0)
            _sig = dict(signal)
            _sig["last_close"] = _entry
            live_shadow.record_signal(
                sig=_sig, atr=float(signal.get("atr") or 0.0),
                sl_tp={"sl": _sl, "t1": signal.get("t1"),
                       "t2": signal.get("t2_close"), "t3": signal.get("t3"),
                       "t4": signal.get("t4"), "t5": signal.get("t5"),
                       "sl_dist": abs(_entry - _sl), "t2_r": 1.6},
                df_5m=None, source="ttrades", opened=True,
                note="shadow uses the canonical 100 USD risk sizing, "
                     "not the TTrades book sizing")
    except Exception as e:
        print(f"  [shadow] skipped: {type(e).__name__}: {str(e)[:120]}")

    SIGNAL_FILE.write_text(json.dumps(signal, indent=2, default=str))
    with LOG_FILE.open("a") as f:
        f.write(json.dumps(signal, default=str) + "\n")
    
    _tg_sent = _load_tg_sent()
    _sig_key = f"{signal.get('strategy')}|{signal.get('ticker')}|{signal.get('ts')}"
    _already = _sig_key in _tg_sent

    if signal.get("actionable") and TG_TOKEN and TG_CHAT and not _already:
        try:
            d_emoji = "↑" if signal["direction"] == "long" else "↓"
            msg = (
                f"🎯 TTrades-Fractal [{signal['grade']}] {TICKER}\n\n"
                f"💰 Entry: ${levels['entry']:,.2f}\n"
                f"🎯 Dir: {signal['direction']} {d_emoji}\n"
                f"📊 Conf: {signal['confidence']}\n"
                f"🛡️ SL: ${levels['sl']:,.2f} (C2 swing + 0.15×ATR)\n"
                f"🎯 T1: ${levels['t1']:,.2f} (1.0R) reduce\n"
                f"🎯 T2 CLOSE: ${levels['t2_close']:,.2f} (1.6R) ← exit target\n"
                f"💎 T3: ${levels['t3']:,.2f} (2.6R) runner\n"
                f"📐 Manipulation -2: ${levels['projection_neg2']:,.2f}\n"
                f"📐 Projection -4: ${levels['projection_neg4']:,.2f}\n"
                f"💼 Units: {levels['units']:.4f} (notional ${levels['notional']:,.0f})\n\n"
                f"💬 {signal['reason']}\n"
                f"📅 Weekly: {weekly_label['profile']}\n"
                f"⏰ {signal['ts']}"
            )
            r = requests.post(
                f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage",
                json={"chat_id": TG_CHAT, "text": msg[:4000]}, timeout=15)
            if r.status_code == 200:
                _tg_sent.add(_sig_key)
                _save_tg_sent(_tg_sent)
            print(f"  [TG] HTTP {r.status_code}")
        except Exception as e:
            print(f"  [TG] {e}")
    elif signal.get("actionable") and _already:
        print(f"  [TG-suppressed] already announced: {_sig_key}")
    else:
        print(f"  [no-action] {signal.get('reason', '?')}")
    
    return 0


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--ticker", default=None,
                    help="override ticker (default: env TTRADES_TICKER or BTC-USD)")
    a = ap.parse_args()
    sys.exit(main(ticker=a.ticker))
