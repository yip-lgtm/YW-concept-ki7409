"""Live shadow ledger for the contextual bandit.

What this is
------------
The backtest prototype answered "would a bandit have beaten the static
rules on the trade log". It could not answer "does a bandit have an edge
live", because that log only covers eight of the thirteen strategies
and because a backtest cannot show the shape of the live signal
stream. This module is the live half: every signal the live scan
produces is written down with the context it had at that moment, the
decision a policy would have made, and the paper result of that
signal.

What this is NOT
----------------
It does not place an order. The live system still trades every signal
that passed its own gates. The bandit only watches, and the comparison
in the report is between three paper books built from the same
signals:

    take_all       what the live system did (every signal it took)
    crt_stair      the static rule book (CRT and Stair only)
    bandit         what the policy would have taken

Files, all under automation/rl_bandit_shadow/live/. They are committed
to git, because CI checks the repository out fresh on every run and a
ledger that does not survive the checkout is a ledger that learns
nothing. It sits outside automation/reports/ on purpose: the report
directories are staged wholesale by other workflows, and two jobs
writing the same file is how a rebase ends in a conflict.

    intents.jsonl       one line per candidate signal, written at decision time
    outcomes.jsonl      one line per resolved paper trade
    state.json          the learner state
    apex_accounts.json  the Apex account buffer state
    report_latest.json  the comparison report
    report_latest.md    the same report, readable

The look-ahead rule
-------------------
An outcome may only be folded into the learner after it has actually
resolved. The state is rebuilt from the outcomes ledger every time
rather than accumulated in place, and only outcomes whose exit time is
at or before the rebuild time are used. The backtest prototype's
look-ahead version made every variant look profitable; the strict
version lost to the static rules. The live ledger has no such switch.
"""
from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

try:
    from zoneinfo import ZoneInfo
    HKT = ZoneInfo("Asia/Hong_Kong")
    NY_TZ = ZoneInfo("America/New_York")
except Exception:  # pragma: no cover
    HKT = timezone(timedelta(hours=8))
    NY_TZ = timezone(timedelta(hours=-5))

import bandit_context
import bandit_policy
import apex_buffer

LONG_DIRECTIONS = ("long", "buy", "up", "bullish", "LONG")


def _repo_root() -> Path:
    if "GITHUB_WORKSPACE" in os.environ:
        return Path(os.environ["GITHUB_WORKSPACE"])
    for parent in Path(__file__).resolve().parents:
        if (parent / "automation").is_dir():
            return parent
    return Path("/workspace/YW-concept-ki7409")


REPO = _repo_root()

# The ledger lives outside automation/reports/ on purpose. Every
# workflow that pushes to main stages broad directories (the TTrades job
# stages all of automation/reports/), and two jobs writing the same file
# is how a rebase ends in a conflict. One directory, one writer per
# file:
#
#   intents.jsonl          written by live_scan
#   intents_ttrades.jsonl  written by the TTrades pipeline
#   outcomes.jsonl         written by the shadow updater
#   state.json             written by the shadow updater
#
SHADOW_DIR = REPO / "automation" / "rl_bandit_shadow" / "live"
INTENTS_FILE = SHADOW_DIR / "intents.jsonl"
INTENTS_FILES = [INTENTS_FILE, SHADOW_DIR / "intents_ttrades.jsonl"]
OUTCOMES_FILE = SHADOW_DIR / "outcomes.jsonl"
STATE_FILE = SHADOW_DIR / "state.json"
REPORT_JSON = SHADOW_DIR / "report_latest.json"
REPORT_MD = SHADOW_DIR / "report_latest.md"
CONTEXT_CACHE = SHADOW_DIR / "context_cache.json"
CONFIG_FILE = REPO / "automation" / "config" / "bandit_shadow.json"

DEFAULT_CONFIG = {
    "enabled": True,
    "active_policy": "hier_ts",
    "policies": ["hier_ts", "linucb"],
    "baseline_crt_stair": ["CRT", "Stair"],
    "prior": {"mean": 0.0, "n": 20.0, "sigma": 1.0},
    "hierarchical": {"kappa_arm": 10.0, "kappa_bucket": 5.0,
                     "explore_scale": 1.0},
    "linucb": {"alpha": 1.0, "c": 0.5},
    "reward": {"cost_usd": 5.0, "risk_usd": 100.0,
               "buffer_penalty_w": 0.35, "consistency_penalty_w": 0.25,
               "allocation_bonus_w": 0.10, "consistency_cap": 0.5,
               "max_accounts": 3},
    "shadow": {"max_hold_hours": 72, "max_intents_per_run": 400},
    "context": {"dxy_symbol": "DX=F", "dxy_cache_minutes": 60,
                "atr_period": 14, "atr_lookback": 200,
                "ert_log_path": "automation/reports/ert/ert_log.jsonl",
                "impute": {"atr_pct": 0.5, "dxy_dir": 0.0,
                           "htf_flow": 0.0, "red_green": 0.0}},
    "vocab": {
        "strategies": ["H-Pattern", "3-Pushes", "Two-Yang", "RSI-Div",
                       "50-20-Pullback", "Stair", "B1", "B1-3in1",
                       "Kell-Cycle", "CRT", "OCS-BTC-5m", "Argon-Gold",
                       "TTrades-Fractal", "TTrades-L12", "TTrades-L13",
                       "TTrades-L14"],
        "tickers": ["MNQ=F", "MES=F", "M2K=F", "MGC=F", "BTC-USD", "GC=F",
                    "SI=F", "ZB=F"],
    },
}

# Strategies the backtest log never covered. The live ledger is the only
# place their numbers can come from.
NO_BACKTEST_STRATEGIES = ["B1", "B1-3in1", "OCS-BTC-5m", "TTrades",
                          "Argon-Gold"]


def load_config() -> dict:
    cfg = json.loads(json.dumps(DEFAULT_CONFIG))
    if CONFIG_FILE.exists():
        try:
            data = json.loads(CONFIG_FILE.read_text())
        except Exception:
            data = {}
        for key, value in (data or {}).items():
            if isinstance(value, dict) and isinstance(cfg.get(key), dict):
                cfg[key].update(value)
            else:
                cfg[key] = value
    return cfg


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).isoformat()


def _parse(ts):
    if not ts:
        return None
    try:
        dt = datetime.fromisoformat(str(ts).replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except Exception:
        return None


def read_intents() -> list:
    """Every intent, from both producers."""
    rows = []
    for path in INTENTS_FILES:
        rows.extend(_read_jsonl(path))
    return rows


def _read_jsonl(path: Path) -> list:
    rows = []
    if not path.exists():
        return rows
    for line in path.read_text(errors="ignore").splitlines():
        line = line.strip()
        if not line or line[0] in "<=>":
            continue
        try:
            rows.append(json.loads(line))
        except Exception:
            continue
    return rows


def _append_jsonl(path: Path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as fh:
        fh.write(json.dumps(row, default=str) + "\n")


def arm_key(strategy: str, ticker: str) -> str:
    return f"{strategy} | {ticker}"


def bucket_key(arm: str, session: str) -> str:
    return f"{arm} | {session}"


# ------------------------------------------------------------------ state
def load_state(now: datetime | None = None) -> dict:
    """The learner state, with the look-ahead guard applied.

    The state is only usable if it was built before the decision. A
    state built in the future means a clock problem or a stale
    checkout, and using it would put outcomes in front of the decision
    that is being made now.
    """
    empty = {"built_at": None, "n_outcomes": 0, "hier": None, "linucb": None}
    if not STATE_FILE.exists():
        return empty
    try:
        state = json.loads(STATE_FILE.read_text())
    except Exception:
        return empty
    built = _parse(state.get("built_at"))
    if now is not None and built is not None and built > now:
        return empty
    return state


def save_state(state: dict) -> None:
    state["updated_at"] = _iso(_now())
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2, default=str))


def _build_learners(cfg: dict, state: dict):
    prior = cfg.get("prior") or {}
    hier = bandit_policy.HierarchicalThompson.from_dict(state.get("hier") or {})
    hier.prior_mean = float(prior.get("mean", hier.prior_mean))
    hier.prior_n = float(prior.get("n", hier.prior_n))
    hier.sigma = float(prior.get("sigma", hier.sigma))
    hcfg = cfg.get("hierarchical") or {}
    hier.kappa_arm = float(hcfg.get("kappa_arm", hier.kappa_arm))
    hier.kappa_bucket = float(hcfg.get("kappa_bucket", hier.kappa_bucket))
    hier.explore_scale = float(hcfg.get("explore_scale", hier.explore_scale))

    vocab = bandit_policy.Vocabulary.from_dict(state.get("vocab") or {})
    if not vocab.strategies:
        vocab = bandit_policy.Vocabulary((cfg.get("vocab") or {}).get("strategies"),
                                         (cfg.get("vocab") or {}).get("tickers"))
    dim = len(vocab.strategies) + len(vocab.tickers) + len(bandit_context.FEATURE_ORDER)
    lcfg = cfg.get("linucb") or {}
    linucb = bandit_policy.LinUCB.from_dict(state.get("linucb") or {})
    if linucb.dim != dim:
        # The weight vector is positional. A dimension change means the
        # old matrix no longer lines up, so it is dropped rather than
        # silently reinterpreted.
        linucb = bandit_policy.LinUCB(dim=dim)
    linucb.alpha = float(lcfg.get("alpha", linucb.alpha))
    linucb.c = float(lcfg.get("c", linucb.c))
    return hier, linucb, vocab


def _feature_row(context: dict, strategy: str, ticker: str,
                 vocab: bandit_policy.Vocabulary, is_long: bool) -> list:
    si, ti = vocab.encode(strategy, ticker)
    row = [0.0] * len(vocab.strategies) + [0.0] * len(vocab.tickers)
    row[si % len(vocab.strategies)] = 1.0
    row[len(vocab.strategies) + (ti % len(vocab.tickers))] = 1.0
    feats = bandit_context.feature_vector(context)
    feats[-1] = 1.0 if is_long else 0.0
    return row + feats


# --------------------------------------------------------------- recording
def record_signal(sig: dict, atr: float, sl_tp: dict | None = None,
                  df_5m=None, source: str = "live_scan",
                  opened: bool = True, now: datetime | None = None,
                  note: str = "") -> dict | None:
    """Write one intent: the context, the decision, and the baselines.

    Called from live_scan right after the live system has decided what
    to do with the signal. The return value is the intent record, or
    None when the shadow is disabled.
    """
    cfg = load_config()
    if not cfg.get("enabled", True):
        return None
    now = now or _now()
    strategy = sig.get("strategy") or "?"
    ticker = sig.get("ticker") or "?"
    direction = sig.get("direction") or "long"
    is_long = str(direction).lower() in LONG_DIRECTIONS

    entry = float(sig.get("last_close") or 0.0)
    levels = dict(sl_tp or {})
    for key in ("sl", "t1", "t2", "t3", "t4", "t5"):
        if levels.get(key) is None and sig.get(key) is not None:
            levels[key] = sig.get(key)
    sl = levels.get("sl")
    if sl is None or entry <= 0:
        return None
    sl_dist = float(levels.get("sl_dist") or abs(entry - float(sl)))
    if sl_dist <= 0:
        return None

    # Position sizing, identical to contract_specs.size_position, so the
    # paper result is worth the same dollars as the live one.
    try:
        from contract_specs import size_position, usd_per_point
        units, risk_usd, size_note = size_position(ticker, sl_dist)
        per_point = usd_per_point(ticker)
    except Exception:
        units, risk_usd, size_note, per_point = None, 0.0, "sizing failed", 1.0
    if units is None:
        units = 1.0
        size_note = "no sizing: single contract"
    rcfg = cfg.get("reward") or {}
    risk_usd = float(risk_usd or rcfg.get("risk_usd", 100.0))

    context = bandit_context.build_context(df_5m=df_5m, ts=sig.get("ts"),
                                           ticker=ticker, cfg=cfg)
    arm = arm_key(strategy, ticker)
    bucket = bucket_key(arm, context["session"])
    intent_id = hashlib.sha1(
        f"{strategy}|{ticker}|{sig.get('ts')}".encode("utf-8")).hexdigest()[:16]

    state = load_state(now=now)
    hier, linucb, vocab = _build_learners(cfg, state)

    decisions = {}
    for policy_name in (cfg.get("policies") or ["hier_ts"]):
        if policy_name == "hier_ts":
            decisions[policy_name] = hier.decide(arm, strategy, bucket, intent_id)
        elif policy_name == "linucb":
            row = _feature_row(context, strategy, ticker, vocab, is_long)
            decisions[policy_name] = linucb.decide(row, intent_id)
    active = cfg.get("active_policy") or "hier_ts"
    decision = dict(decisions.get(active) or decisions.get("hier_ts") or {})
    decision["policy"] = active

    # Which Apex accounts would carry this trade, and how much buffer is
    # left in them.
    accounts = apex_buffer.load_accounts()
    accounts = apex_buffer.refresh_from_ops_dd_hold(accounts)
    states = apex_buffer.account_states(accounts)
    allocation = apex_buffer.choose_allocation(
        states, risk_usd, int((cfg.get("reward") or {}).get("max_accounts", 3)))

    intent = {
        "intent_id": intent_id,
        "signal_id": f"{strategy}|{ticker}|{sig.get('ts')}",
        "source": source,
        "strategy": strategy,
        "ticker": ticker,
        "direction": direction,
        "arm": arm,
        "bucket": bucket,
        "grade": sig.get("grade"),
        "confidence": sig.get("confidence"),
        "decision_ts": _iso(now),
        "signal_ts": sig.get("ts"),
        "entry": entry,
        "atr": float(atr or 0.0),
        "sl": float(sl),
        "t1": float(levels.get("t1") or 0.0),
        "t2": float(levels.get("t2") or 0.0),
        "t3": float(levels.get("t3") or 0.0),
        "t4": float(levels.get("t4") or levels.get("t3") or 0.0),
        "t5": float(levels.get("t5") or levels.get("t3") or 0.0),
        "sl_dist": sl_dist,
        "t2_r": float(levels.get("t2_r") or 1.618),
        "t1_r": float(levels.get("t1_r") or 1.0),
        "breakeven_at_r": float(levels.get("breakeven_at_r") or 0.0),
        "partial_at_r": float(levels.get("partial_at_r") or 0.0),
        "units": round(float(units), 6),
        "usd_per_point": float(per_point),
        "risk_usd": round(risk_usd, 2),
        "sizing_note": (size_note + (" | " + note if note else "")),
        "context": context,
        "decision": decision,
        "decisions": decisions,
        "allocation": allocation,
        "n_accounts": len(allocation),
        "account_buffers": states,
        "baselines": {
            "take_all": True,
            "crt_stair": strategy in (cfg.get("baseline_crt_stair") or []),
        },
        "live_opened": bool(opened),
        "paper_trade": bool(opened),
        "state_built_at": state.get("built_at"),
        "state_n_outcomes": int(state.get("n_outcomes") or 0),
    }
    target = (SHADOW_DIR / "intents_ttrades.jsonl") if source == "ttrades" \
        else INTENTS_FILE
    _append_jsonl(target, intent)
    return intent


# ------------------------------------------------------------- paper exit
def detect_exit(pos: dict, df) -> dict | None:
    """Walk bars after the entry and return the first SL / T2-T5 hit.

    This mirrors live_scan_tracker.check_position_exit exactly: same
    order of checks (SL before T2 before T1, T1 does not close), same
    breakeven move, same R multiples. test_live_shadow.py asserts the
    two implementations agree, and the runtime report reconciles the
    shadow's paper results against the live book.
    """
    if df is None or getattr(df, "empty", True):
        return None
    direction = str(pos.get("direction", "long"))
    entry = float(pos.get("entry", 0.0))
    sl = float(pos.get("sl", 0.0))
    t1 = float(pos.get("t1", 0.0))
    t2 = float(pos.get("t2", 0.0))
    t3 = float(pos.get("t3", 0.0))
    t4 = float(pos.get("t4", t3))
    t5 = float(pos.get("t5", t3))
    t2_r = float(pos.get("t2_r", 1.618) or 1.618)
    breakeven_at_r = float(pos.get("breakeven_at_r", 0.0) or 0.0)
    sl_dist = abs(entry - sl)
    cur_sl = sl
    is_long = direction.lower() in LONG_DIRECTIONS

    for i, (ts, bar) in enumerate(df.iterrows()):
        high = float(bar["High"])
        low = float(bar["Low"])
        if is_long:
            hit_sl = low <= cur_sl
            hit_t1 = high >= t1
            hit_t2 = high >= t2
            hit_t3 = high >= t3
            hit_t4 = high >= t4
            hit_t5 = high >= t5
        else:
            hit_sl = high >= cur_sl
            hit_t1 = low <= t1
            hit_t2 = low <= t2
            hit_t3 = low <= t3
            hit_t4 = low <= t4
            hit_t5 = low <= t5

        if hit_sl:
            exit_price = cur_sl
            exit_level = "SL"
            r_multiple = -1.0 if cur_sl == sl else 0.0
        elif hit_t2:
            exit_price = t2
            exit_level = "T2"
            r_multiple = t2_r
        elif hit_t1:
            continue
        elif hit_t3:
            exit_price = t3
            exit_level = "T3"
            r_multiple = 2.618
        elif hit_t4:
            exit_price = t4
            exit_level = "T4"
            r_multiple = 3.618
        elif hit_t5:
            exit_price = t5
            exit_level = "T5"
            r_multiple = 5.0
        else:
            if breakeven_at_r > 0 and sl_dist > 0:
                r_now = ((high - entry) / sl_dist if is_long
                         else (entry - low) / sl_dist)
                if r_now >= breakeven_at_r:
                    cur_sl = entry
            continue

        sign = 1 if is_long else -1
        mult = float(pos.get("usd_per_point") or 1.0)
        units = float(pos.get("units") or 1.0)
        pnl_usd = (exit_price - entry) * sign * mult * units
        return {
            "exit_time": str(ts),
            "exit_price": exit_price,
            "exit_level": exit_level,
            "R_multiple": r_multiple,
            "pnl_usd": round(pnl_usd, 2),
            "pnl_points": round((exit_price - entry) * sign, 4),
            "bars_held": i + 1,
        }
    return None


def _fetch_bars(symbol: str, days: int = 7, interval_min: int = 5):
    from data_source import fetch_bars
    return fetch_bars(symbol, days=days, interval_min=interval_min)


def _bars_since(df, since_iso: str):
    import pandas as pd
    if df is None or getattr(df, "empty", True):
        return df
    try:
        start = pd.Timestamp(since_iso)
        if start.tzinfo is None:
            start = start.tz_localize("UTC")
        if df.index.tz is None:
            naive = start.tz_convert(None) if start.tzinfo else start
            return df[df.index >= naive]
        return df[df.index >= start]
    except Exception:
        return df


def resolve_open_intents(fetch=None, now: datetime | None = None) -> dict:
    """Resolve the paper trades that have not resolved yet."""
    cfg = load_config()
    now = now or _now()
    intents = read_intents()
    outcomes = _read_jsonl(OUTCOMES_FILE)
    done = {o.get("intent_id") for o in outcomes}
    pending = [i for i in intents
               if i.get("intent_id") not in done and i.get("paper_trade")]
    max_hold = float((cfg.get("shadow") or {}).get("max_hold_hours", 72))
    limit = int((cfg.get("shadow") or {}).get("max_intents_per_run", 400))
    pending = pending[-limit:]
    fetch = fetch or _fetch_bars

    bars_cache = {}
    resolved = []
    still_open = 0
    for intent in pending:
        ticker = intent.get("ticker")
        decision_dt = _parse(intent.get("decision_ts"))
        if decision_dt is None:
            continue
        try:
            if ticker not in bars_cache:
                bars_cache[ticker] = fetch(ticker, 7, 5)
            df = _bars_since(bars_cache[ticker], intent.get("decision_ts"))
        except Exception:
            still_open += 1
            continue
        hit = detect_exit(intent, df)
        age_h = (now - decision_dt).total_seconds() / 3600.0
        if hit is None:
            if age_h > max_hold and df is not None and not getattr(df, "empty", True):
                close = float(df["Close"].iloc[-1])
                sign = 1 if str(intent.get("direction", "long")).lower() in LONG_DIRECTIONS else -1
                sl_dist = float(intent.get("sl_dist") or 0.0)
                r_mult = (close - float(intent.get("entry", 0.0))) * sign / sl_dist if sl_dist else 0.0
                mult = float(intent.get("usd_per_point") or 1.0)
                units = float(intent.get("units") or 1.0)
                hit = {
                    "exit_time": str(df.index[-1]),
                    "exit_price": close,
                    "exit_level": "TIMEOUT",
                    "R_multiple": round(r_mult, 4),
                    "pnl_usd": round((close - float(intent.get("entry", 0.0))) * sign * mult * units, 2),
                    "pnl_points": round((close - float(intent.get("entry", 0.0))) * sign, 4),
                    "bars_held": int(len(df)),
                }
            else:
                still_open += 1
                continue
        outcome = _build_outcome(intent, hit, cfg, now)
        _append_jsonl(OUTCOMES_FILE, outcome)
        resolved.append(outcome)
    return {"resolved": len(resolved), "still_open": still_open,
            "n_intents": len(intents),
            "n_outcomes": len(outcomes) + len(resolved)}


def _build_outcome(intent: dict, hit: dict, cfg: dict, now: datetime) -> dict:
    rcfg = cfg.get("reward") or {}
    cost = float(rcfg.get("cost_usd", 5.0))
    risk = float(intent.get("risk_usd") or rcfg.get("risk_usd", 100.0)) or 100.0
    pnl = float(hit.get("pnl_usd") or 0.0)
    net_pnl = pnl - cost
    net_r = net_pnl / risk

    accounts = apex_buffer.load_accounts()
    accounts = apex_buffer.refresh_from_ops_dd_hold(accounts)
    states = apex_buffer.account_states(accounts)
    exit_dt = _parse(hit.get("exit_time")) or now
    day = exit_dt.astimezone(HKT).strftime("%Y-%m-%d")
    series_after = apex_buffer.day_pnl_series(accounts)
    series_after[day] = series_after.get(day, 0.0) + pnl
    terms = apex_buffer.shape_reward(
        net_r=net_r, pnl_usd=pnl, risk_usd=risk,
        allocation=intent.get("allocation") or [], states=states,
        series_after=series_after, cfg=cfg)

    return {
        "intent_id": intent.get("intent_id"),
        "signal_id": intent.get("signal_id"),
        "arm": intent.get("arm"),
        "bucket": intent.get("bucket"),
        "strategy": intent.get("strategy"),
        "ticker": intent.get("ticker"),
        "direction": intent.get("direction"),
        # The prices that define the trade, copied from the intent so the
        # outcomes ledger stands on its own: a reader of outcomes.jsonl
        # should not have to open intents.jsonl to know where it entered.
        "entry": intent.get("entry"),
        "sl": intent.get("sl"),
        "decision_ts": intent.get("decision_ts"),
        "exit_ts": hit.get("exit_time"),
        "resolved_ts": _iso(now),
        "exit_level": hit.get("exit_level"),
        "exit_price": hit.get("exit_price"),
        "R_multiple": hit.get("R_multiple"),
        "pnl_usd": pnl,
        "cost_usd": cost,
        "net_pnl_usd": round(net_pnl, 2),
        "net_r": round(net_r, 5),
        "reward": terms.get("reward"),
        "reward_terms": terms,
        "decision": intent.get("decision"),
        "allocation": intent.get("allocation"),
        "bars_held": hit.get("bars_held"),
        "day": day,
    }


# ----------------------------------------------------------------- state
def rebuild_state(now: datetime | None = None) -> dict:
    """Rebuild the learner state from the outcomes ledger.

    Only outcomes that had already resolved are folded in, so a decision
    can never use the result of a trade that was still open.
    """
    cfg = load_config()
    now = now or _now()
    intents = {i.get("intent_id"): i for i in read_intents()}
    outcomes = _read_jsonl(OUTCOMES_FILE)
    hier, linucb, vocab = _build_learners(cfg, {})
    n_used = 0
    for outcome in sorted(outcomes, key=lambda o: str(o.get("exit_ts") or "")):
        exit_dt = _parse(outcome.get("exit_ts"))
        if exit_dt is None or exit_dt > now:
            continue
        intent = intents.get(outcome.get("intent_id"))
        if intent is None:
            continue
        reward = float(outcome.get("reward")
                       if outcome.get("reward") is not None
                       else outcome.get("net_r") or 0.0)
        hier.observe(intent.get("arm") or "?", intent.get("strategy") or "?",
                     reward, bucket=intent.get("bucket"))
        context = intent.get("context") or {}
        is_long = str(intent.get("direction", "long")).lower() in LONG_DIRECTIONS
        row = _feature_row(context, intent.get("strategy") or "?",
                           intent.get("ticker") or "?", vocab, is_long)
        linucb.observe(row, reward)
        n_used += 1
    state = {
        "built_at": _iso(now),
        "n_outcomes": n_used,
        "n_outcomes_total": len(outcomes),
        "hier": hier.to_dict(),
        "linucb": linucb.to_dict(),
        "vocab": vocab.to_dict(),
    }
    save_state(state)
    return state


# ---------------------------------------------------------------- report
def _profit_factor(wins: list, losses: list):
    """Profit factor, or None when the book has no losing trade.

    A book with wins and no losses has an infinite profit factor, not
    a very large one. Dividing by an epsilon to dodge the zero printed
    156800000000.00 for a single winning trade, which reads like a
    measurement and is not one. None means "no losses to divide by";
    the report prints it as infinity.
    """
    gross_win = sum(wins)
    gross_loss = abs(sum(losses))
    if gross_loss <= 0:
        return None if gross_win > 0 else 0.0
    return round(gross_win / gross_loss, 2)


def _group_metrics(rows: list) -> dict:
    if not rows:
        return {"n": 0, "net_pnl_usd": 0.0, "net_r": 0.0, "win_rate": 0.0,
                "avg_net_r": 0.0, "max_drawdown_usd": 0.0,
                "profit_factor": 0.0, "best_day_share": 0.0,
                "days": {}, "exit_levels": {}}
    pnls = []
    rs = []
    days = {}
    levels = {}
    for row in rows:
        pnl = float(row.get("net_pnl_usd") or 0.0)
        pnls.append(pnl)
        rs.append(float(row.get("net_r") or 0.0))
        day = row.get("day") or "?"
        days[day] = days.get(day, 0.0) + pnl
        level = row.get("exit_level") or "?"
        levels[level] = levels.get(level, 0) + 1
    cum = 0.0
    peak = 0.0
    max_dd = 0.0
    for pnl in pnls:
        cum += pnl
        peak = max(peak, cum)
        max_dd = max(max_dd, peak - cum)
    wins = [p for p in pnls if p > 0]
    losses = [p for p in pnls if p <= 0]
    total_profit = sum(days.values())
    best_share = (max(days.values()) / total_profit) if total_profit > 0 else 0.0
    return {
        "n": len(rows),
        "net_pnl_usd": round(sum(pnls), 2),
        "net_r": round(sum(rs), 3),
        "win_rate": round(len(wins) / len(rows) * 100, 1) if rows else 0.0,
        "avg_net_r": round(sum(rs) / len(rs), 4) if rs else 0.0,
        "max_drawdown_usd": round(max_dd, 2),
        "profit_factor": _profit_factor(wins, losses),
        "best_day_share": round(best_share, 4),
        "days": {k: round(v, 2) for k, v in sorted(days.items())},
        "exit_levels": levels,
    }


def _reconcile(outcomes: list) -> dict:
    """Compare the paper results against the live book.

    The shadow trades the same signal with the same entry, stop and
    sizing, so its paper result should equal the live result. Any
    difference is a bug in the shadow harness, not in the market, and
    it is reported rather than smoothed over.
    """
    live_path = REPO / "automation" / "reports" / "live_scan" / "trades.jsonl"
    live = {t.get("signal_id"): t for t in _read_jsonl(live_path)}
    matched = 0
    mismatched = 0
    details = []
    for outcome in outcomes:
        sid = outcome.get("signal_id")
        trade = live.get(sid)
        if not trade:
            continue
        matched += 1
        diffs = []
        if str(trade.get("exit_level")) != str(outcome.get("exit_level")):
            diffs.append("exit_level %s vs %s" % (trade.get("exit_level"),
                                                   outcome.get("exit_level")))
        try:
            lp = float(trade.get("R_multiple") or 0.0)
            op = float(outcome.get("R_multiple") or 0.0)
            if abs(lp - op) > 0.01:
                diffs.append("R %.3f vs %.3f" % (lp, op))
        except Exception:
            pass
        try:
            from contract_specs import trade_pnl_usd
            lp = float(trade_pnl_usd(trade))
            op = float(outcome.get("pnl_usd") or 0.0)
            if abs(lp - op) > 1.0:
                diffs.append("pnl %.2f vs %.2f" % (lp, op))
        except Exception:
            pass
        if diffs:
            mismatched += 1
            details.append({"signal_id": sid, "diffs": diffs})
    return {"n_matched": matched, "n_mismatched": mismatched,
            "examples": details[:10]}


def build_report(now: datetime | None = None) -> dict:
    cfg = load_config()
    now = now or _now()
    rcfg = cfg.get("reward") or {}
    intents = read_intents()
    outcomes = _read_jsonl(OUTCOMES_FILE)
    by_intent = {i.get("intent_id"): i for i in intents}
    resolved = [o for o in outcomes if by_intent.get(o.get("intent_id"))]

    def pick(predicate):
        return [o for o in resolved
                if predicate(o, by_intent.get(o.get("intent_id")) or {})]

    bandit_rows = pick(lambda o, i: bool((i.get("decision") or {}).get("take")))
    take_all_rows = pick(lambda o, i: bool(i.get("paper_trade")))
    crt_rows = pick(lambda o, i: bool((i.get("baselines") or {}).get("crt_stair")))

    groups = {
        "bandit": _group_metrics(bandit_rows),
        "take_all": _group_metrics(take_all_rows),
        "crt_stair_only": _group_metrics(crt_rows),
    }

    # Per strategy, so the five strategies with no backtest history can
    # be read directly.
    per_strategy = {}
    for row in resolved:
        strat = row.get("strategy") or "?"
        entry = per_strategy.setdefault(strat, {
            "n_resolved": 0, "n_bandit_taken": 0,
            "net_pnl_usd": 0.0, "bandit_net_pnl_usd": 0.0, "net_r": 0.0})
        entry["n_resolved"] += 1
        entry["net_pnl_usd"] = round(entry["net_pnl_usd"]
                                     + float(row.get("net_pnl_usd") or 0.0), 2)
        entry["net_r"] = round(entry["net_r"] + float(row.get("net_r") or 0.0), 3)
        intent = by_intent.get(row.get("intent_id")) or {}
        if (intent.get("decision") or {}).get("take"):
            entry["n_bandit_taken"] += 1
            entry["bandit_net_pnl_usd"] = round(
                entry["bandit_net_pnl_usd"] + float(row.get("net_pnl_usd") or 0.0), 2)

    # Context coverage: which features were actually measured.
    feat_total = {"atr_pct": 0, "dxy_dir": 0, "htf_flow": 0, "red_green": 0}
    for intent in intents:
        ctx = intent.get("context") or {}
        for key in feat_total:
            if key in (ctx.get("values") or {}):
                feat_total[key] += 1

    # An intent the gate blocked never became a paper position, so it
    # is not an open trade. Counting it as one overstated the open
    # book: the resolver only ever carries paper_trade intents, and the
    # live book never carried the blocked signal either.
    resolved_ids = {o.get("intent_id") for o in resolved}
    unresolved = [i for i in intents if i.get("intent_id") not in resolved_ids]
    n_open_paper = len([i for i in unresolved if i.get("paper_trade")])
    n_blocked = len([i for i in unresolved if not i.get("paper_trade")])

    accounts = apex_buffer.load_accounts()
    accounts = apex_buffer.refresh_from_ops_dd_hold(accounts)
    states = apex_buffer.account_states(accounts)

    report = {
        "generated_at": _iso(now),
        "shadow_only": True,
        "note": ("Paper comparison. The live system traded every signal it "
                 "gated through; this ledger only records what a bandit "
                 "would have done with the same signals."),
        "n_intents": len(intents),
        "n_resolved": len(resolved),
        "n_open": n_open_paper,
        "n_blocked_unresolved": n_blocked,
        "active_policy": cfg.get("active_policy"),
        "policies_logged": cfg.get("policies"),
        "groups": groups,
        "take_rate": round(len(bandit_rows) / len(resolved), 4) if resolved else 0.0,
        "per_strategy": dict(sorted(per_strategy.items())),
        "no_backtest_strategies": {
            name: per_strategy.get(name, {"n_resolved": 0,
                                           "net_pnl_usd": 0.0,
                                           "n_bandit_taken": 0})
            for name in NO_BACKTEST_STRATEGIES},
        "context_coverage": {k: {"n_measured": v, "n_total": len(intents),
                                 "pct": round(v / len(intents) * 100, 1) if intents else 0.0}
                             for k, v in feat_total.items()},
        "reconciliation": _reconcile(resolved),
        "apex_accounts": states,
        "day_pnl_series": {k: round(v, 2) for k, v in
                           sorted(apex_buffer.day_pnl_series(accounts).items())},
        "best_day_share": round(apex_buffer.best_day_share(
            apex_buffer.day_pnl_series(accounts)), 4),
    }
    return report


def write_report(report: dict) -> None:
    REPORT_JSON.parent.mkdir(parents=True, exist_ok=True)
    REPORT_JSON.write_text(json.dumps(report, indent=2, default=str))
    REPORT_MD.write_text(render_markdown(report))


def render_markdown(report: dict) -> str:
    groups = report.get("groups") or {}
    lines = []
    lines.append("# RL bandit live shadow")
    lines.append("")
    lines.append(f"- Generated: {report.get('generated_at')}")
    lines.append("- Shadow only: the live system traded every signal it gated "
                 "through. This ledger records what a bandit would have done "
                 "with the same signals.")
    lines.append(f"- Intents: {report.get('n_intents')} | resolved: "
                 f"{report.get('n_resolved')} | still open: {report.get('n_open')}"
                 f" | blocked before paper: "
                 f"{report.get('n_blocked_unresolved', 0)}")
    lines.append(f"- Active policy: {report.get('active_policy')} | bandit "
                 f"take rate: {report.get('take_rate')}")
    lines.append("")
    lines.append("## Paper books")
    lines.append("")
    lines.append("| group | n | net P/L | net R | win rate | max DD | "
                 "PF | best-day share |")
    lines.append("|---|---|---|---|---|---|---|---|")
    for name in ("bandit", "take_all", "crt_stair_only"):
        g = groups.get(name) or {}
        pf = g.get("profit_factor")
        pf_text = "inf" if pf is None else f"{pf:.2f}"
        lines.append(f"| {name} | {g.get('n', 0)} | "
                     f"{g.get('net_pnl_usd', 0):,.2f} USD "
                     f"| {g.get('net_r', 0):+.2f} | {g.get('win_rate', 0):.1f}% "
                     f"| {g.get('max_drawdown_usd', 0):,.2f} "
                     f"| {pf_text} "
                     f"| {g.get('best_day_share', 0):.2%} |")
    lines.append("")
    lines.append("## Per strategy")
    lines.append("")
    lines.append("| strategy | resolved | bandit taken | all net P/L | "
                 "bandit net P/L | net R |")
    lines.append("|---|---|---|---|---|---|")
    for name, row in (report.get("per_strategy") or {}).items():
        lines.append(f"| {name} | {row.get('n_resolved', 0)} "
                     f"| {row.get('n_bandit_taken', 0)} "
                     f"| {row.get('net_pnl_usd', 0):,.2f} "
                     f"| {row.get('bandit_net_pnl_usd', 0):,.2f} "
                     f"| {row.get('net_r', 0):+.2f} |")
    lines.append("")
    lines.append("## Coverage of the strategies with no backtest data")
    lines.append("")
    lines.append("| strategy | resolved | bandit taken | net P/L |")
    lines.append("|---|---|---|---|")
    for name, row in (report.get("no_backtest_strategies") or {}).items():
        lines.append(f"| {name} | {row.get('n_resolved', 0)} "
                     f"| {row.get('n_bandit_taken', 0)} "
                     f"| {row.get('net_pnl_usd', 0):,.2f} |")
    lines.append("")
    rec = report.get("reconciliation") or {}
    lines.append("## Reconciliation against the live book")
    lines.append("")
    lines.append(f"- Matched signals: {rec.get('n_matched', 0)}")
    lines.append(f"- Mismatched: {rec.get('n_mismatched', 0)}")
    for ex in (rec.get("examples") or [])[:5]:
        lines.append(f"  - {ex.get('signal_id')}: "
                     f"{', '.join(ex.get('diffs') or [])}")
    lines.append("")
    lines.append("## Context features measured")
    lines.append("")
    for key, cov in (report.get("context_coverage") or {}).items():
        lines.append(f"- {key}: {cov.get('n_measured', 0)}/{cov.get('n_total', 0)} "
                     f"({cov.get('pct', 0)}%)")
    lines.append("")
    lines.append("## Apex buffer")
    lines.append("")
    for acc in (report.get("apex_accounts") or []):
        lines.append(f"- {acc.get('id')}: buffer {acc.get('buffer_usd', 0):,.2f} USD "
                     f"left, day P/L {acc.get('day_pnl', 0):,.2f}, "
                     f"hold={acc.get('hold')}")
    lines.append("")
    return "\n".join(lines) + "\n"
