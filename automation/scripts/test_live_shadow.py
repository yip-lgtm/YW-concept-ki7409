#!/usr/bin/env python3
"""Self-tests for the live shadow. No network, no API key.

Run: python3 automation/scripts/test_live_shadow.py

What is asserted here
---------------------
- The paper exit logic agrees with the live tracker's exit logic, bar
  for bar. If they drift, every number in the shadow report is fiction.
- The hierarchical learner hands a strategy's estimate to an arm that
  has no evidence of its own, and the global prior to a strategy that
  has none. That is what lets the five strategies with no backtest
  data start learning instead of sitting at "no opinion" forever.
- A decision can never use an outcome that had not resolved yet.
- The LinUCB bonus shrinks as the evidence accumulates.
- The Apex buffer penalty bites when the buffer is thin and stays quiet
  when it is not.
- The 50% consistency penalty fires exactly when the best day owns more
  than half of the profit.
- The allocation action spreads the risk when there are enough accounts
  to absorb it and concentrates it when there are not.
- The report's three paper books are computed from the same intents.
"""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import apex_buffer  # noqa: E402
import bandit_context  # noqa: E402
import bandit_policy  # noqa: E402
import live_shadow  # noqa: E402

FAILURES = []
TMP = Path(tempfile.mkdtemp(prefix="shadow-test-"))


def check(name: str, condition: bool, detail: str = "") -> None:
    if condition:
        print("  PASS %s" % name)
    else:
        print("  FAIL %s %s" % (name, detail))
        FAILURES.append(name)


def _bars(rows):
    idx = pd.date_range("2026-12-13T10:00:00", periods=len(rows), freq="5min",
                        tz="UTC")
    df = pd.DataFrame(rows, columns=["Open", "High", "Low", "Close", "Volume"])
    df.index = idx
    return df


def _position(**over):
    pos = {
        "direction": "long", "entry": 100.0, "sl": 98.0, "t1": 102.0,
        "t2": 103.236, "t3": 104.9, "t4": 106.6, "t5": 110.0,
        "sl_dist": 2.0, "t2_r": 1.618, "breakeven_at_r": 0.0,
        "usd_per_point": 10.0, "units": 1.0, "ticker": "TEST",
        "exit_arm": "CONTROL",
    }
    pos.update(over)
    return pos


# --------------------------------------------------------------- exit logic
def test_exit_matches_live_tracker():
    """The shadow's exit logic must equal the live tracker's."""
    try:
        from live_scan_tracker import check_position_exit
    except Exception as e:
        check("exit parity (tracker import)", False, str(e)[:120])
        return
    cases = [
        ("stop", _bars([[100, 100.5, 99.5, 100.0, 1],
                        [100, 100.2, 97.5, 98.0, 1]])),
        ("target", _bars([[100, 100.5, 99.5, 100.0, 1],
                          [100, 103.5, 99.8, 103.0, 1]])),
        ("no hit", _bars([[100, 100.5, 99.5, 100.0, 1],
                          [100, 100.6, 99.4, 100.2, 1]])),
    ]
    for name, df in cases:
        pos = _position()
        mine = live_shadow.detect_exit(pos, df)
        theirs = check_position_exit(pos, df)
        if theirs is None:
            check("exit parity %s" % name, mine is None,
                  "shadow=%s tracker=None" % mine)
        else:
            same = (mine is not None
                    and mine["exit_level"] == theirs["exit_level"]
                    and abs(mine["exit_price"] - theirs["exit_price"]) < 1e-9
                    and abs(mine["R_multiple"] - theirs["R_multiple"]) < 1e-9)
            check("exit parity %s" % name, same,
                  "shadow=%s tracker=%s" % (mine, theirs))


# ------------------------------------------------------------------ learner
def test_hierarchical_prior():
    hier = bandit_policy.HierarchicalThompson(prior_mean=0.0, prior_n=20.0,
                                               sigma=1.0, kappa_arm=10.0,
                                               kappa_bucket=5.0)
    hier.observe("CRT | GC=F", "CRT", 1.0)
    mu_seen, _ = hier.posterior("CRT | GC=F", "CRT")
    mu_sibling, _ = hier.posterior("CRT | MGC=F", "CRT")
    mu_strategy = hier._mu_strategy("CRT")
    mu_stranger, _ = hier.posterior("B1 | GC=F", "B1")
    check("unseen arm inherits its strategy", abs(mu_sibling - mu_strategy) < 1e-9,
          "sibling=%s strategy=%s" % (mu_sibling, mu_strategy))
    check("seen arm is above the strategy", mu_seen > mu_sibling,
          "seen=%s sibling=%s" % (mu_seen, mu_sibling))
    check("unknown strategy sits on the global prior", abs(mu_stranger) < 1e-9,
          "stranger=%s" % mu_stranger)


def test_linucb_bonus_shrinks():
    lin = bandit_policy.LinUCB(dim=3, alpha=1.0, c=0.5)
    x = [1.0, 0.0, 0.0]
    before = lin.score(x)["bonus"]
    for _ in range(50):
        lin.observe(x, 1.0)
    after = lin.score(x)["bonus"]
    check("linucb bonus shrinks with evidence", after < before,
          "before=%s after=%s" % (before, after))
    check("linucb mean learns the reward", lin.score(x)["mean"] > 0.5,
          "mean=%s" % lin.score(x)["mean"])


# ------------------------------------------------------------------ look-ahead
def test_state_has_no_lookahead():
    live_shadow.INTENTS_FILE = TMP / "intents.jsonl"
    live_shadow.INTENTS_FILES = [live_shadow.INTENTS_FILE]
    live_shadow.OUTCOMES_FILE = TMP / "outcomes.jsonl"
    live_shadow.STATE_FILE = TMP / "state.json"
    intent = {
        "intent_id": "abc123", "arm": "CRT | GC=F", "bucket": "CRT | GC=F | London",
        "strategy": "CRT", "ticker": "GC=F", "direction": "long",
        "decision_ts": "2026-12-13T10:00:00+00:00",
        "context": {"values": {"atr_pct": 0.5}, "imputed": {}, "session": "London"},
    }
    with live_shadow.INTENTS_FILE.open("w") as fh:
        fh.write(json.dumps(intent) + "\n")
    outcome = {
        "intent_id": "abc123", "signal_id": "CRT|GC=F|2026-12-13T10:00:00+00:00",
        "arm": "CRT | GC=F", "strategy": "CRT", "ticker": "GC=F",
        "direction": "long", "exit_ts": "2026-12-13T14:00:00+00:00",
        "net_r": 1.2, "reward": 1.1, "pnl_usd": 120.0, "net_pnl_usd": 115.0,
        "exit_level": "T2", "day": "2026-12-13",
        "decision": {"take": True},
    }
    with live_shadow.OUTCOMES_FILE.open("w") as fh:
        fh.write(json.dumps(outcome) + "\n")
    early = datetime(2026, 12, 13, 12, 0, tzinfo=timezone.utc)
    late = datetime(2026, 12, 13, 18, 0, tzinfo=timezone.utc)
    state_early = live_shadow.rebuild_state(now=early)
    state_late = live_shadow.rebuild_state(now=late)
    check("no outcome before it resolved", state_early["n_outcomes"] == 0,
          "n=%s" % state_early["n_outcomes"])
    check("outcome folded in after it resolved", state_late["n_outcomes"] == 1,
          "n=%s" % state_late["n_outcomes"])


# -------------------------------------------------------------------- reward
def test_buffer_penalty():
    cfg = {"reward": {"buffer_penalty_w": 1.0, "consistency_penalty_w": 0.0,
                      "allocation_bonus_w": 0.0, "consistency_cap": 0.5}}
    thin = apex_buffer.shape_reward(1.0, 100.0, 100.0, ["A"],
                                    [{"id": "A", "buffer_usd": 40.0}],
                                    {"d": 10.0}, cfg)
    fat = apex_buffer.shape_reward(1.0, 100.0, 100.0, ["A"],
                                   [{"id": "A", "buffer_usd": 400.0}],
                                   {"d": 10.0}, cfg)
    check("thin buffer is penalised", thin["buffer_penalty"] > 0,
          "penalty=%s" % thin["buffer_penalty"])
    check("fat buffer is not penalised", fat["buffer_penalty"] == 0,
          "penalty=%s" % fat["buffer_penalty"])
    check("thin buffer earns less than fat", thin["reward"] < fat["reward"],
          "thin=%s fat=%s" % (thin["reward"], fat["reward"]))


def test_consistency_penalty():
    cfg = {"reward": {"buffer_penalty_w": 0.0, "consistency_penalty_w": 1.0,
                      "allocation_bonus_w": 0.0, "consistency_cap": 0.5}}
    ok = apex_buffer.shape_reward(1.0, 100.0, 100.0, [],
                                  [], {"d1": 50.0, "d2": 50.0}, cfg)
    broke = apex_buffer.shape_reward(1.0, 100.0, 100.0, [],
                                     [], {"d1": 800.0, "d2": 200.0}, cfg)
    check("balanced book has no consistency penalty", ok["consistency_penalty"] == 0,
          "penalty=%s" % ok["consistency_penalty"])
    check("one dominant day is penalised", broke["consistency_penalty"] > 0,
          "penalty=%s" % broke["consistency_penalty"])
    check("best day share is reported", broke["best_day_share"] > 0.79,
          "share=%s" % broke["best_day_share"])


def test_allocation_action():
    one = apex_buffer.choose_allocation(
        [{"id": "A", "buffer_usd": 400.0, "hold": False}], 100.0, 3)
    check("single account can take a full trade", one == ["A"], "got %s" % one)
    thin = apex_buffer.choose_allocation(
        [{"id": "A", "buffer_usd": 40.0, "hold": False},
         {"id": "B", "buffer_usd": 400.0, "hold": False}], 100.0, 3)
    check("thin account is left out", thin == ["B"], "got %s" % thin)
    spread = apex_buffer.choose_allocation(
        [{"id": "A", "buffer_usd": 400.0, "hold": False},
         {"id": "B", "buffer_usd": 400.0, "hold": False},
         {"id": "C", "buffer_usd": 400.0, "hold": False}], 100.0, 3)
    check("risk spreads when the accounts can absorb it", len(spread) == 3,
          "got %s" % spread)
    held = apex_buffer.choose_allocation(
        [{"id": "A", "buffer_usd": 400.0, "hold": True}], 100.0, 3)
    check("an account on hold takes nothing", held == [], "got %s" % held)


# ------------------------------------------------------------------- context
def test_atr_percentile():
    rows = []
    for i in range(60):
        close = 100.0 + i * 0.1
        rows.append([close, close + 0.5, close - 0.5, close, 1])
    df = _bars(rows)
    pct = bandit_context.atr_percentile(df, 14, 200)
    check("atr percentile is a rank", pct is not None and 0.0 <= pct <= 1.0,
          "pct=%s" % pct)
    wide = []
    for i in range(60):
        close = 100.0
        span = 1.0 + i * 0.5
        wide.append([close, close + span, close - span, close, 1])
    pct_wide = bandit_context.atr_percentile(_bars(wide), 14, 200)
    check("a wider range ranks higher", pct_wide is not None and pct_wide > pct,
          "wide=%s narrow=%s" % (pct_wide, pct))


def test_session_buckets():
    # ET is UTC-5 in December. The boundaries are the prototype's:
    # <2 Asia/Overnight, <7 London, <12 NY-AM, else NY-PM.
    cases = [("2026-12-13T02:00:00+00:00", "Asia/Overnight"),  # 21:00 ET
             ("2026-12-13T10:00:00+00:00", "London"),          # 05:00 ET
             ("2026-12-13T12:00:00+00:00", "NY-AM"),           # 07:00 ET
             ("2026-12-13T17:00:00+00:00", "NY-PM"),           # 12:00 ET
             ("2026-12-13T23:00:00+00:00", "Asia/Overnight")]  # 18:00 ET
    for iso, expected in cases:
        dt = datetime.fromisoformat(iso)
        got = bandit_context.session_bucket(dt)
        check("session %s -> %s" % (iso, expected), got == expected, "got %s" % got)


def test_context_marks_missing_features():
    feed = TMP / "ert.jsonl"
    feed.write_text(json.dumps({"ticker": "GC=F", "red_green": "green",
                                "htf_flow": 0.4}) + "\n")
    ctx = bandit_context.build_context(df_5m=None, ts="2026-12-13T17:00:00+00:00",
                                        ticker="GC=F", cfg={},
                                        fetch=lambda *a, **k: pd.DataFrame(),
                                        feed_records=[
                                            {"ticker": "GC=F", "red_green": "green",
                                             "htf_flow": 0.4}])
    check("feed values are read", ctx["values"].get("red_green") == 1.0
          and ctx["values"].get("htf_flow") == 0.4, str(ctx["values"]))
    check("missing features are named", "atr_pct" in ctx["missing"],
          str(ctx["missing"]))
    check("missing features are imputed", "atr_pct" in ctx["imputed"],
          str(ctx["imputed"]))


# ------------------------------------------------------------------ recording
def test_record_signal_writes_an_intent():
    """The production recording path: the hook live_scan calls."""
    live_shadow.INTENTS_FILE = TMP / "rec_intents.jsonl"
    live_shadow.INTENTS_FILES = [live_shadow.INTENTS_FILE]
    apex_buffer.ACCOUNTS_FILE = TMP / "rec_accounts.json"
    bandit_context.REPO = TMP  # keep the context cache out of the repo
    sig = {
        "strategy": "B1", "ticker": "GC=F", "direction": "long",
        "grade": "A", "confidence": 80, "last_close": 2400.0,
        "ts": "2026-12-13T15:00:00+00:00", "sl": 2395.0, "t1": 2410.0,
        "t2": 2413.0, "t3": 2415.0, "t4": 2417.0, "t5": 2420.0,
        "sl_dist": 5.0,
    }
    intent = live_shadow.record_signal(
        sig=sig, atr=3.125,
        sl_tp={"sl": 2395.0, "t1": 2410.0, "t2": 2413.0, "t3": 2415.0,
               "t4": 2417.0, "t5": 2420.0, "sl_dist": 5.0, "t2_r": 1.618},
        df_5m=None, source="live_scan", opened=True)
    check("intent is written", intent is not None)
    if intent is None:
        return
    check("arm is strategy and ticker", intent["arm"] == "B1 | GC=F",
          intent["arm"])
    check("a decision is recorded",
          "take" in (intent.get("decision") or {})
          and bool((intent.get("decision") or {}).get("policy")),
          str(intent.get("decision")))
    check("the context is recorded",
          "values" in (intent.get("context") or {})
          and "session" in (intent.get("context") or {}),
          str(list((intent.get("context") or {}).keys())))
    check("the baselines are recorded",
          (intent.get("baselines") or {}).get("take_all") is True
          and (intent.get("baselines") or {}).get("crt_stair") is False,
          str(intent.get("baselines")))
    check("the account allocation is recorded",
          isinstance(intent.get("allocation"), list),
          str(intent.get("allocation")))
    rows = live_shadow._read_jsonl(live_shadow.INTENTS_FILE)
    check("the intent reached the ledger", len(rows) == 1, "%d rows" % len(rows))


# -------------------------------------------------------------------- report
def test_report_books():
    live_shadow.INTENTS_FILE = TMP / "r_intents.jsonl"
    live_shadow.INTENTS_FILES = [live_shadow.INTENTS_FILE]
    live_shadow.OUTCOMES_FILE = TMP / "r_outcomes.jsonl"
    live_shadow.STATE_FILE = TMP / "r_state.json"
    intents = [
        {"intent_id": "i1", "strategy": "CRT", "ticker": "GC=F",
         "paper_trade": True, "decision": {"take": True},
         "baselines": {"crt_stair": True}},
        {"intent_id": "i2", "strategy": "B1", "ticker": "GC=F",
         "paper_trade": True, "decision": {"take": False},
         "baselines": {"crt_stair": False}},
    ]
    with live_shadow.INTENTS_FILE.open("w") as fh:
        for row in intents:
            fh.write(json.dumps(row) + "\n")
    outcomes = [
        {"intent_id": "i1", "signal_id": "s1", "strategy": "CRT", "ticker": "GC=F",
         "exit_ts": "2026-12-13T12:00:00+00:00", "net_pnl_usd": 100.0,
         "net_r": 1.0, "exit_level": "T2", "day": "2026-12-13"},
        {"intent_id": "i2", "signal_id": "s2", "strategy": "B1", "ticker": "GC=F",
         "exit_ts": "2026-12-13T12:00:00+00:00", "net_pnl_usd": -105.0,
         "net_r": -1.05, "exit_level": "SL", "day": "2026-12-13"},
    ]
    with live_shadow.OUTCOMES_FILE.open("w") as fh:
        for row in outcomes:
            fh.write(json.dumps(row) + "\n")
    report = live_shadow.build_report()
    groups = report["groups"]
    check("bandit took one trade", groups["bandit"]["n"] == 1,
          str(groups["bandit"]))
    check("take-all took both", groups["take_all"]["n"] == 2,
          str(groups["take_all"]))
    check("CRT+Stair took one", groups["crt_stair_only"]["n"] == 1,
          str(groups["crt_stair_only"]))
    check("bandit P/L is the taken trade", groups["bandit"]["net_pnl_usd"] == 100.0,
          str(groups["bandit"]["net_pnl_usd"]))
    check("take-all P/L is both trades",
          groups["take_all"]["net_pnl_usd"] == -5.0,
          str(groups["take_all"]["net_pnl_usd"]))
    check("take rate is half", report["take_rate"] == 0.5,
          str(report["take_rate"]))


def test_profit_factor_and_open_count():
    """A book with no losses has an undefined profit factor, and an
    intent the gate blocked is not an open paper position."""
    live_shadow.INTENTS_FILE = TMP / "pf_intents.jsonl"
    live_shadow.INTENTS_FILES = [live_shadow.INTENTS_FILE]
    live_shadow.OUTCOMES_FILE = TMP / "pf_outcomes.jsonl"
    live_shadow.STATE_FILE = TMP / "pf_state.json"

    def write(intents, outcomes):
        with live_shadow.INTENTS_FILE.open("w") as fh:
            for row in intents:
                fh.write(json.dumps(row) + "\n")
        with live_shadow.OUTCOMES_FILE.open("w") as fh:
            for row in outcomes:
                fh.write(json.dumps(row) + "\n")

    def intent(iid, strategy, paper, take):
        return {"intent_id": iid, "strategy": strategy, "ticker": "GC=F",
                "paper_trade": paper, "decision": {"take": take},
                "baselines": {"crt_stair": False}}

    def outcome(iid, strategy, pnl, r, level):
        return {"intent_id": iid, "signal_id": iid, "strategy": strategy,
                "ticker": "GC=F", "exit_ts": "2026-12-13T12:00:00+00:00",
                "net_pnl_usd": pnl, "net_r": r, "exit_level": level,
                "day": "2026-12-13"}

    # One win, no losses, and one intent the gate blocked.
    write([intent("p1", "CRT", True, True),
           intent("p2", "B1", False, False)],
          [outcome("p1", "CRT", 100.0, 1.0, "T2")])
    report = live_shadow.build_report()
    pf = report["groups"]["bandit"]["profit_factor"]
    check("no losses means an undefined profit factor, not a huge one",
          pf is None, str(pf))
    check("the report prints it as infinity",
          "| inf " in live_shadow.render_markdown(report),
          live_shadow.render_markdown(report)[:400])
    check("a blocked intent is not an open paper position",
          report["n_open"] == 0, str(report["n_open"]))
    check("the blocked intent is still counted separately",
          report["n_blocked_unresolved"] == 1,
          str(report["n_blocked_unresolved"]))

    # One win and one loss: the ordinary case still divides.
    write([intent("p1", "CRT", True, True),
           intent("p3", "B1", True, True)],
          [outcome("p1", "CRT", 100.0, 1.0, "T2"),
           outcome("p3", "B1", -105.0, -1.05, "SL")])
    report = live_shadow.build_report()
    check("profit factor divides when there are losses",
          report["groups"]["bandit"]["profit_factor"] == 0.95,
          str(report["groups"]["bandit"]["profit_factor"]))


def test_resolver_writes_a_self_contained_outcome():
    """The outcomes ledger has to stand on its own: the entry and the
    stop are copied from the intent, so a reader never has to open the
    intents file to know where the trade started."""
    live_shadow.INTENTS_FILE = TMP / "res_intents.jsonl"
    live_shadow.INTENTS_FILES = [live_shadow.INTENTS_FILE]
    live_shadow.OUTCOMES_FILE = TMP / "res_outcomes.jsonl"
    live_shadow.STATE_FILE = TMP / "res_state.json"
    intent = {
        "intent_id": "r1", "signal_id": "CRT|TEST|2026-12-13T10:00:00+00:00",
        "arm": "CRT | TEST", "bucket": "CRT | TEST | London",
        "strategy": "CRT", "ticker": "TEST", "direction": "long",
        "entry": 100.0, "sl": 98.0, "sl_dist": 2.0, "t1": 102.0,
        "t2": 103.236, "t3": 104.9, "t4": 106.6, "t5": 110.0,
        "t2_r": 1.618, "breakeven_at_r": 0.0, "partial_at_r": 0.0,
        "usd_per_point": 10.0, "units": 5.0, "risk_usd": 100.0,
        "decision_ts": "2026-12-13T10:00:00+00:00",
        "decision": {"take": True}, "paper_trade": True,
        "baselines": {"take_all": True, "crt_stair": True},
        "allocation": ["PAAPEX…091"],
        "context": {"values": {"atr_pct": 0.5}, "imputed": {},
                    "session": "London"},
    }
    with live_shadow.INTENTS_FILE.open("w") as fh:
        fh.write(json.dumps(intent) + "\n")
    bars = _bars([[100, 100.5, 99.5, 100.0, 1],
                  [100, 100.2, 97.5, 98.0, 1]])
    res = live_shadow.resolve_open_intents(
        fetch=lambda ticker, days, interval: bars,
        now=datetime(2026, 12, 13, 12, 0, tzinfo=timezone.utc))
    check("the paper trade resolved", res.get("resolved") == 1, str(res))
    rows = live_shadow._read_jsonl(live_shadow.OUTCOMES_FILE)
    check("one outcome was written", len(rows) == 1, "%d rows" % len(rows))
    if not rows:
        return
    out = rows[0]
    check("the outcome carries the entry price",
          out.get("entry") == 100.0, str(out.get("entry")))
    check("the outcome carries the stop",
          out.get("sl") == 98.0, str(out.get("sl")))
    check("the stop out is priced at -1R",
          abs(float(out.get("R_multiple") or 0) + 1.0) < 1e-9,
          str(out.get("R_multiple")))
    check("the loss is net of the cost",
          float(out.get("net_pnl_usd") or 0) < 0, str(out.get("net_pnl_usd")))


def main() -> int:

    print("=== live shadow self-test ===")
    for fn in (test_exit_matches_live_tracker, test_hierarchical_prior,
               test_linucb_bonus_shrinks, test_state_has_no_lookahead,
               test_buffer_penalty, test_consistency_penalty,
               test_allocation_action, test_atr_percentile,
               test_session_buckets, test_context_marks_missing_features,
               test_record_signal_writes_an_intent,
               test_report_books,
               test_profit_factor_and_open_count,
               test_resolver_writes_a_self_contained_outcome):
        try:
            fn()
        except Exception as e:
            print("  FAIL %s raised %s: %s" % (fn.__name__, type(e).__name__, e))
            FAILURES.append(fn.__name__)
    shutil.rmtree(TMP, ignore_errors=True)
    if FAILURES:
        print("=== %d FAILED: %s ===" % (len(FAILURES), ", ".join(FAILURES)))
        return 1
    print("=== all tests passed ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())
