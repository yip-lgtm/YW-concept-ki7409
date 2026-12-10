#!/usr/bin/env python3
"""Regression test for the arena's position rules.

Three defects let the arena book trades it should never have opened:

  1. A flip could open a second, opposite position on the same ticker.
     The old guard only blocked a repeat in the same direction, so
     OCS-BTC-5m ended up holding a BTC short and a BTC long at once.
  2. GC=F and MGC=F are the same metal quoted per troy ounce. The live
     book gates one of them out for every strategy that trades both
     (test_crt_gold_dedup.py); the arena kept them as two independent
     instruments, so one gold signal opened two gold positions and the
     risk was counted twice.
  3. A signal whose stop sat on the wrong side of the entry - a long
     with its stop above the entry - opened a position that could only
     ever lose. One TTrades-L13 trade did exactly that.

The test drives replay_agent() over a synthetic frame with a stubbed
detector, so it exercises the real entry path instead of a copy of it.
No network, no API key.
"""
from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "automation" / "scripts"))
sys.path.insert(0, str(REPO / "automation" / "src"))
os.environ.setdefault("MINIMAX_API_KEY", "dummy-for-test")

_spec = importlib.util.spec_from_file_location(
    "arena", str(REPO / "automation" / "scripts" / "arena.py"))
arena = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(arena)

FAILURES: list[str] = []


def _frames(n: int = 2, low: float = 95.0, high: float = 110.0,
            close: float = 100.0) -> pd.DataFrame:
    idx = pd.date_range("2026-12-09 15:00", periods=n, freq="5min", tz="UTC")
    return pd.DataFrame(
        {"Open": [close] * n, "High": [high] * n,
         "Low": [low] * n, "Close": [close] * n},
        index=idx,
    )


class _FakeHub:
    """Stands in for the arena's DataHub: one frame set per ticker."""

    def __init__(self, table: dict):
        self._table = table

    def frames(self, ticker: str):
        df = self._table.get(ticker)
        if df is None:
            return None
        return {"df_5m": df,
                "atr": pd.Series([5.0] * len(df), index=df.index)}


def _sig(ticker: str, direction: str, entry: float, sl: float) -> dict:
    return {
        "strategy": "Test", "ticker": ticker, "direction": direction,
        "entry": entry, "sl": sl, "t1": None, "t2": None, "t3": None,
        "sl_dist": abs(entry - sl), "atr": 5.0, "strength": 90.0,
        "reason": "test",
    }


def _replay(spec: dict, universe: list, table: dict, sig_for) -> dict:
    """Run replay_agent over the stubbed frames and return the account."""
    acct = {"positions": [], "cursors": {}, "cooldowns": {}, "realised_usd": 0.0}
    rules = {"universe": universe, "max_positions_per_agent": 5,
             "cooldown_bars": 0, "risk_budget_usd": 100.0}
    saved_detect = arena.detect_at
    saved_append = arena.append_trade
    arena.detect_at = lambda sp, ticker, fr, hub, idx, rl: sig_for(ticker, idx)
    arena.append_trade = lambda name, trade: None
    try:
        arena.replay_agent(spec, acct, _FakeHub(table), rules)
    finally:
        arena.detect_at = saved_detect
        arena.append_trade = saved_append
    return acct


def check_stop_on_wrong_side() -> None:
    """A stop on the wrong side of the entry must be rejected."""
    if not arena._stop_on_wrong_side(_sig("BTC-USD", "long", 100.0, 105.0)):
        FAILURES.append("long with stop above entry was not flagged")
    if not arena._stop_on_wrong_side(_sig("BTC-USD", "short", 100.0, 95.0)):
        FAILURES.append("short with stop below entry was not flagged")
    if arena._stop_on_wrong_side(_sig("BTC-USD", "long", 100.0, 93.0)):
        FAILURES.append("a valid long stop was flagged")
    if arena._stop_on_wrong_side(_sig("BTC-USD", "short", 100.0, 107.0)):
        FAILURES.append("a valid short stop was flagged")
    print("[stop] wrong-side stops flagged, valid stops accepted")


def check_stop_rejected_in_replay() -> None:
    """The wrong-side signal must not open a position."""
    spec = {"name": "Test", "family": "live_scan", "instruments": ["BTC-USD"]}
    table = {"BTC-USD": _frames(2)}
    acct = _replay(spec, ["BTC-USD"], table,
                   lambda tk, i: _sig(tk, "long", 100.0, 105.0))
    if acct["positions"]:
        FAILURES.append(
            f"a long with its stop above the entry opened "
            f"{len(acct['positions'])} position(s)")
    print(f"[stop] replay opened {len(acct['positions'])} position(s)")


def check_no_opposite_position() -> None:
    """A flip must not open a second position on the same ticker."""
    spec = {"name": "Test", "family": "live_scan", "instruments": ["BTC-USD"]}
    table = {"BTC-USD": _frames(2)}
    acct = _replay(spec, ["BTC-USD"], table,
                   lambda tk, i: _sig(tk, "long" if i == 0 else "short",
                                     100.0, 93.0 if i == 0 else 107.0))
    positions = acct["positions"]
    if len(positions) != 1:
        FAILURES.append(
            f"a flip opened {len(positions)} positions, expected 1")
    elif positions[0]["direction"] != "long":
        FAILURES.append(f"the first position was replaced: {positions[0]}")
    print(f"[flip] positions after a flip: {len(positions)} "
          f"({[p['direction'] for p in positions]})")


def check_gold_dedup() -> None:
    """One gold signal must not open both GC=F and MGC=F."""
    spec = {"name": "Test", "family": "live_scan",
            "instruments": ["GC=F", "MGC=F"]}
    table = {"GC=F": _frames(1), "MGC=F": _frames(1)}
    acct = _replay(spec, ["GC=F", "MGC=F"], table,
                   lambda tk, i: _sig(tk, "long", 100.0, 93.0))
    positions = acct["positions"]
    if len(positions) != 1:
        FAILURES.append(
            f"one gold signal opened {len(positions)} positions, expected 1")
    print(f"[gold] positions for one gold signal: {len(positions)} "
          f"({[p['ticker'] for p in positions]})")


def check_underlying_map() -> None:
    if arena._underlying("GC=F") != arena._underlying("MGC=F"):
        FAILURES.append("GC=F and MGC=F are not the same underlying")
    if arena._underlying("BTC-USD") != "BTC-USD":
        FAILURES.append("BTC-USD was collapsed into another underlying")
    if arena._underlying("MNQ=F") == arena._underlying("MES=F"):
        FAILURES.append("MNQ=F and MES=F were collapsed into one underlying")
    print("[map] GC=F and MGC=F share an underlying, the rest do not")


def check_normal_signal_still_opens() -> None:
    """The guards must not block an ordinary entry."""
    spec = {"name": "Test", "family": "live_scan", "instruments": ["BTC-USD"]}
    table = {"BTC-USD": _frames(2)}
    acct = _replay(spec, ["BTC-USD"], table,
                   lambda tk, i: _sig(tk, "long", 100.0, 93.0))
    if len(acct["positions"]) != 1:
        FAILURES.append(
            f"a normal signal opened {len(acct['positions'])} positions, expected 1")
    print(f"[normal] positions opened: {len(acct['positions'])}")


def main() -> int:
    check_stop_on_wrong_side()
    check_stop_rejected_in_replay()
    check_no_opposite_position()
    check_gold_dedup()
    check_underlying_map()
    check_normal_signal_still_opens()
    if FAILURES:
        print("\nFAILED:")
        for f in FAILURES:
            print(f"  - {f}")
        return 1
    print("\n✓ arena position rules hold")
    return 0


if __name__ == "__main__":
    sys.exit(main())
