"""The report audit's own tests.

The audit is only worth having if it is right about what it flags. A
report-audit layer that cries wolf is worse than none, because the first
false alarm teaches the reader to ignore it.

These tests use synthetic trades so they check the logic rather than
whatever happens to be in the log today.

Run: python3 automation/scripts/test_report_audit.py
"""
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "src"))

import report_audit_lib as L  # noqa: E402

FAILURES = []


def check(label, condition, detail=""):
    if condition:
        print("  ok    %s" % label)
    else:
        print("  FAIL  %s %s" % (label, detail))
        FAILURES.append(label)


def trade(ts, r, pnl_stored=None, ticker="MNQ=F", strategy="CRT"):
    return {
        "strategy": strategy,
        "ticker": ticker,
        "exit_time": ts.isoformat(),
        "R_multiple": r,
        "sl_dist": 20.0,
        "units": 1.0,
        "usd_per_point": 5.0,
        "pnl_usd": pnl_stored if pnl_stored is not None else r * 100.0,
        "status": "closed",
    }


BASE = datetime(2026, 12, 1, tzinfo=timezone.utc)
FIELDS = ("n_trades", "wins", "losses", "win_rate", "profit_factor",
          "total_R", "total_pnl_usd")

print("== the metrics a report publishes ==")
rows = [trade(BASE + timedelta(hours=i), 1.618 if i % 2 else -1.0)
        for i in range(10)]
m = L.trade_metrics(rows)
check("ten trades are counted", m["n_trades"] == 10, m)
check("five won and five lost", m["wins"] == 5 and m["losses"] == 5, m)
check("the win rate is half", abs(m["win_rate"] - 0.5) < 1e-9, m)
check("the R total is right", abs(m["total_R"] - (5 * 1.618 - 5)) < 1e-6, m)
check("the dollar total is right",
      abs(m["total_pnl_usd"] - (5 * 161.8 - 500)) < 0.01, m)

print()
print("== a report is a prefix of the log, not a window of today ==")
grown = rows + [trade(BASE + timedelta(hours=20), -1.0),
                trade(BASE + timedelta(hours=21), -1.0)]
reported = {"n_trades": 10, "wins": 5, "losses": 5, "win_rate": 0.5,
            "profit_factor": m["profit_factor"], "total_R": m["total_R"],
            "total_pnl_usd": m["total_pnl_usd"]}
hit, _ = L.match_prefix_window(grown, reported, since=BASE - timedelta(days=1),
                                fields=FIELDS)
check("the prefix that reproduces the report is found", hit == 10, hit)

print()
print("== a report of zeroes is a real answer ==")
empty = {"n_trades": 0, "wins": 0, "losses": 0, "win_rate": 0.0,
         "profit_factor": 0.0, "total_R": 0.0, "total_pnl_usd": 0.0}
hit, _ = L.match_prefix_window(rows, empty, since=BASE - timedelta(days=1),
                                fields=tuple(empty))
check("a paused strategy matches the empty prefix", hit == 0, hit)

print()
print("== numbers that cannot be produced are not matched ==")
wrong = dict(reported)
wrong["total_pnl_usd"] = 999999.0
hit, _ = L.match_prefix_window(grown, wrong, since=BASE - timedelta(days=1),
                                fields=("n_trades", "total_pnl_usd"))
check("an impossible number matches nothing", hit is None, hit)

print()
print("== the old dollar definition is told apart from a wrong number ==")
legacy_rows = [trade(BASE + timedelta(hours=i), 1.618 if i % 2 else -1.0,
                      pnl_stored=1.618 if i % 2 else -1.0)
                for i in range(10)]
legacy_m = L.legacy_trade_metrics(legacy_rows)
legacy_reported = {"n_trades": 10, "wins": 5, "losses": 5, "win_rate": 0.5,
                   "profit_factor": legacy_m["profit_factor"],
                   "total_R": legacy_m["total_R"],
                   "total_pnl_usd": legacy_m["total_pnl_usd"]}
DOLLAR_FIELDS = ("n_trades", "wins", "losses", "profit_factor", "total_R",
                 "total_pnl_usd")
canonical_hit, _ = L.match_prefix_window(legacy_rows, legacy_reported,
                                          since=BASE - timedelta(days=1),
                                          fields=DOLLAR_FIELDS)
legacy_hit, _ = L.match_prefix_window(legacy_rows, legacy_reported,
                                       since=BASE - timedelta(days=1),
                                       fields=DOLLAR_FIELDS, pnl_fn=L.legacy_pnl)
check("the canonical dollar result does not match the old one",
      canonical_hit is None, canonical_hit)
check("the old dollar definition does match", legacy_hit == 10, legacy_hit)

print()
print("== comparison tolerates the rounding each report does ==")
check("equal numbers match", L.close_enough(1.303, 1.303, 0.01))
check("rounding inside the tolerance matches",
      L.close_enough(1.303, 1.293, 0.01))
check("a real difference does not match", not L.close_enough(1.303, 1.28, 0.01))
check("trade counts are compared exactly",
      not L.close_enough(195, 197, 0.01))

print()
print("== the window edge can move a little ==")
anchor = BASE + timedelta(days=20)
edges = L.since_candidates(anchor, timedelta(days=20))
check("there is more than one edge to try", len(edges) > 1, len(edges))
check("the first edge is the scheduled one",
      edges[0] == anchor - timedelta(days=20), edges[0])

print()
print("== the OCS log has no strategy field ==")
check("the forced name is known", L.FORCE_NAME.get("ocs") == "OCS-BTC-5m")

print()
if FAILURES:
    print("SELF-TEST FAILED: %d check(s) - %s" % (len(FAILURES), ", ".join(FAILURES)))
    sys.exit(1)
print("SELF-TEST 全部通過")
