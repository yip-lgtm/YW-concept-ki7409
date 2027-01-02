#!/usr/bin/env python3
"""Regression test for the settlement evidence gate.

Why this test exists
---------------------
The gate used to ask for MORE trades in the rolling 14-day window than
the window held on promotion day (n_trades > n at last promotion). Those
are two different rolling windows: the oldest trades fall out every day,
so n drifts DOWN and the bar set on promotion day is almost never cleared
again.

Measured on 2027-01-02 (settlement_2027-01-02.json):
  CRT          n=12  last promotion n=243
  Stair        n=22  last promotion n=72
  Two-Yang     n=29  last promotion n=35
  H-Pattern    n=6   last promotion n=13
All of them had promote_ok=True (PF/WR/RR passed) and sat at the same
level for 44-72 days. Between 2026-12-31 and 2027-01-02 nothing was
promoted at all.

What is checked here:
  1. a never-promoted agent passes the gate (nothing to compare against)
  2. new evidence = closed trades inside the window whose exit date is
     AFTER the last promotion date (HKT), at least the agent min_trades
  3. an agent promoted yesterday with 0 new trades is still blocked, and
     the blocked reason carries the numbers
  4. exactly min_trades passes, min_trades - 1 does not
  5. a trade that exits 23:30 UTC counts as the next HKT day
  6. the old rule would have blocked case 2 - this is what makes the
     test discriminating (12 > 243 is false)

No network, no API key, no trades.jsonl needed.
"""
from __future__ import annotations

import importlib.util
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPTS = REPO / "automation" / "scripts"
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(REPO / "automation" / "src"))

spec = importlib.util.spec_from_file_location("daily_settlement", str(SCRIPTS / "daily_settlement.py"))
ds = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ds)

FAILURES: list[str] = []
HKT = timezone(timedelta(hours=8))


def check(cond: bool, msg: str) -> None:
    if not cond:
        FAILURES.append(msg)


def trades_after(day: str, n: int) -> list[dict]:
    """n closed trades exiting at 12:00 UTC on the given day."""
    base = datetime.fromisoformat(day + "T12:00:00+00:00")
    return [{"strategy": "X", "status": "closed",
             "exit_time": (base + timedelta(hours=i)).isoformat()} for i in range(n)]


def hist(date: str, action: str = "promote", n_trades: int | None = None) -> list[dict]:
    return [{"date": date, "action": action, "n_trades": n_trades}]


def main() -> int:
    # 1. never promoted -> nothing to compare against
    reason, last_day, new_since = ds.evidence_gate([], {"history": []}, 1, 10)
    check(reason is None and last_day is None, f"never-promoted agent blocked: {reason}")
    print("[check] never promoted -> passes")

    # 2. promoted 46 days ago, 12 trades inside the window since -> passes
    tr = trades_after("2026-12-25", 12)
    cur = {"history": hist("2026-11-17", "promote", 243)}
    reason, last_day, new_since = ds.evidence_gate(tr, cur, 19, 10)
    check(reason is None and new_since == 12 and last_day == "2026-11-17",
          f"CRT-like case blocked: reason={reason} new={new_since}")
    print(f"[check] 12 new trades since promotion -> passes (new={new_since})")

    # 6. the old rule would have blocked exactly this case
    old_rule_passes = 12 > 243
    check(old_rule_passes is False,
          "old rule unexpectedly passes the CRT case - the test lost its teeth")
    print("[check] old rule on the same data: 12 > 243 is False -> would block")

    # 3. promoted yesterday, 0 new trades -> blocked with numbers in the reason
    cur2 = {"history": hist("2026-12-31", "promote", 5)}
    tr_old = trades_after("2026-12-20", 4)
    reason, _d, new_since = ds.evidence_gate(tr_old, cur2, 4, 10)
    check(reason is not None and new_since == 0, f"fresh promotion not blocked: {reason}")
    check("2026-12-31" in (reason or "") and "0" in (reason or ""),
          f"blocked reason missing numbers: {reason}")
    print(f"[check] promoted 12-31, 0 new trades -> blocked: {reason}")

    # 4. boundary: exactly required passes, one short fails
    cur3 = {"history": hist("2026-11-17", "promote", 243)}
    tr_exact = trades_after("2026-12-25", 10)
    r_ok, _d, n_ok = ds.evidence_gate(tr_exact, cur3, 19, 10)
    check(r_ok is None and n_ok == 10, f"exactly min_trades blocked: {r_ok}")
    tr_short = trades_after("2026-12-25", 9)
    r_no, _d, n_no = ds.evidence_gate(tr_short, cur3, 19, 10)
    check(r_no is not None and n_no == 9, f"min_trades-1 not blocked: {r_no}")
    print("[check] boundary: 10 passes, 9 blocked")

    # 5. HKT date boundary: exit 23:30 UTC on 12-31 is already 01-01 HKT
    boundary_trade = [{"status": "closed", "exit_time": "2026-12-31T23:30:00+00:00"}]
    n_boundary = ds.new_trades_since(boundary_trade, "2026-12-31", HKT)
    check(n_boundary == 1, f"HKT date boundary wrong: {n_boundary}")
    n_before = ds.new_trades_since(boundary_trade, "2027-01-01", HKT)
    check(n_before == 0, f"HKT date boundary counted a trade twice: {n_before}")
    print("[check] exit 23:30 UTC on 12-31 counts as 01-01 HKT")

    # require_new_evidence=false keeps the old "off switch" behaviour
    r_off, _d, _n = ds.evidence_gate(tr_short, cur3, 19, 10, require_new=False)
    check(r_off is None, f"require_new=False still blocked: {r_off}")
    print("[check] require_new_evidence=False -> gate off")

    # 7. streak advances at most once per HKT day. strategy-ranking.yml runs
    # daily_settlement.py twice (its own step, then settlement_llm_intervene
    # re-runs it). Before this cap, an agent went 0 -> 1 -> 2 in one run and
    # promoted on what was meant to be "2 consecutive days".
    s0 = ds.next_streak({"streak": 0, "last_settled": "2027-01-01"}, "2027-01-02", True)
    check(s0 == 1, f"first qualifying day of a new day gave streak {s0}")
    s_same = ds.next_streak({"streak": 1, "last_settled": "2027-01-02"}, "2027-01-02", True)
    check(s_same == 1, f"same-day re-run advanced the streak to {s_same}")
    s_next = ds.next_streak({"streak": 1, "last_settled": "2027-01-02"}, "2027-01-03", True)
    check(s_next == 2, f"next qualifying day gave streak {s_next}")
    s_fail = ds.next_streak({"streak": 1, "last_settled": "2027-01-02"}, "2027-01-03", False)
    check(s_fail == 0, f"a failed day did not reset the streak: {s_fail}")
    print("[check] streak: 0->1, same-day re-run stays 1, next day 2, failure resets")

    if FAILURES:
        print("\nFAILED:")
        for f in FAILURES:
            print(f"  - {f}")
        return 1
    print("\nOK: settlement evidence gate behaves")
    return 0


if __name__ == "__main__":
    sys.exit(main())
