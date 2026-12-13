#!/usr/bin/env python3
"""Regression test for the pending-grade queue.

Context: 2026-12-13 the Token Plan ran out mid-day. Every grading call
came back HTTP 402, and each candidate was dropped with "[skip] conf 0".
The outage cost an unknown number of signals because nothing recorded
them. The queue in automation/src/pending_grades.py fixes that.

The dangerous half is the replay. open_live_position() fills at
sig["last_close"], so replaying a stale detection verbatim would book a
trade at a price the market left behind minutes earlier - a fabricated
fill. These checks pin down the two gates that stop it (age and price
drift) plus the bookkeeping that keeps a failing candidate from renewing
its own lease forever.

Run directly; needs no network, no API key, no pandas.
"""
from __future__ import annotations

import importlib.util
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / "automation" / "src"
sys.path.insert(0, str(SRC))

FAILURES: list[str] = []


def load(name="pending_grades"):
    spec = importlib.util.spec_from_file_location(
        name + "_t", SRC / "pending_grades.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


pg = load()
NOW = datetime(2026, 12, 13, 12, 0, 0, tzinfo=timezone.utc)


def entry(age_min=5.0, price=47000.0, **extra):
    """A queued candidate detected age_min minutes ago at price."""
    e = {
        "orig_ts": (NOW - timedelta(minutes=age_min)).isoformat(),
        "queued_ts": (NOW - timedelta(minutes=age_min)).isoformat(),
        "attempts": 1,
        "last_error": "HTTP 402: insufficient_balance_error",
        "detection": {
            "strategy": "H-Pattern",
            "ticker": "BTC-USD",
            "direction": "long",
            "last_close": price,
        },
    }
    e.update(extra)
    return e


def check(name, cond, detail=""):
    if cond:
        print("[ok]   " + name)
    else:
        FAILURES.append(name + ": " + str(detail))
        print("[FAIL] " + name + " " + str(detail))


def check_decide() -> None:
    """The freshness and drift gates."""
    # Fresh and unmoved -> replay.
    v, why = pg.decide(entry(age_min=5, price=47000.0), 47010.0, 200.0, now=NOW)
    check("fresh + flat -> replay", v == "replay", "got %s (%s)" % (v, why))

    # Older than the TTL -> expired, never replayed. A five-hour-old
    # detection is not a signal any more; this is what a long Token Plan
    # outage produces.
    v, why = pg.decide(entry(age_min=300), 47000.0, 200.0, now=NOW)
    check("5h old -> expired", v == "expired", "got %s (%s)" % (v, why))

    # Just inside / just outside the TTL boundary.
    v, _ = pg.decide(entry(age_min=pg.PENDING_TTL_MIN - 1), 47000.0, 200.0, now=NOW)
    check("inside TTL -> replay", v == "replay", "got %s" % v)
    v, _ = pg.decide(entry(age_min=pg.PENDING_TTL_MIN + 1), 47000.0, 200.0, now=NOW)
    check("outside TTL -> expired", v == "expired", "got %s" % v)

    # Price ran away as a percentage -> drift. Do not open at the new
    # price pretending it is the old setup.
    v, why = pg.decide(entry(age_min=5, price=47000.0), 47500.0, 200.0, now=NOW)
    check("price ran 1pct -> drift", v == "drift", "got %s (%s)" % (v, why))

    # Small move but large relative to a tiny ATR -> drift, caught by the
    # ATR leg rather than the percentage leg.
    v, why = pg.decide(entry(age_min=5, price=47000.0), 47060.0, 50.0, now=NOW)
    check("move over 0.5 ATR -> drift", v == "drift", "got %s (%s)" % (v, why))

    # No current price (that ticker is closed) -> keep queued, do not
    # silently discard.
    v, why = pg.decide(entry(age_min=5), None, 200.0, now=NOW)
    check("no current price -> no_data", v == "no_data", "got %s (%s)" % (v, why))

    # A detection with no usable price cannot be drift-checked, so it must
    # not be replayed.
    v, why = pg.decide(entry(age_min=5, price=0.0), 47000.0, 200.0, now=NOW)
    check("no detection price -> expired", v == "expired", "got %s (%s)" % (v, why))

    # Clock skew: a future timestamp must not read as infinitely fresh.
    v, why = pg.decide(entry(age_min=-30), 47000.0, 200.0, now=NOW)
    check("future orig_ts -> expired", v == "expired", "got %s (%s)" % (v, why))


def check_queue_roundtrip() -> None:
    """enqueue / load / save, including the retry bookkeeping."""
    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / "pending_grades.jsonl"
        det = {
            "strategy": "H-Pattern", "ticker": "BTC-USD", "direction": "long",
            "last_close": 47000.0, "strength": 80,
            "df_5m": object(),  # must not end up on disk
        }
        e1 = pg.enqueue(path, det, "HTTP 402: insufficient_balance_error", now=NOW)
        check("enqueue keeps orig_ts", e1["orig_ts"] == NOW.isoformat(), e1["orig_ts"])
        check("enqueue records the real error",
              "402" in e1["last_error"], e1["last_error"])

        loaded = pg.load(path)
        check("load returns the entry", len(loaded) == 1, len(loaded))
        check("DataFrames are stripped before writing",
              "df_5m" not in loaded[0]["detection"], list(loaded[0]["detection"]))

        # A retry must preserve the original timestamp and count up, so a
        # candidate that fails every scan still expires on schedule.
        det2 = dict(loaded[0]["detection"])
        det2["_orig_ts"] = loaded[0]["orig_ts"]
        det2["_replay_attempts"] = loaded[0]["attempts"]
        e2 = pg.enqueue(path, det2, "HTTP 402 again",
                        now=NOW + timedelta(minutes=20))
        check("retry preserves orig_ts", e2["orig_ts"] == e1["orig_ts"], e2["orig_ts"])
        check("retry counts the attempt", e2["attempts"] == 2, e2["attempts"])

        later = NOW + timedelta(minutes=20)
        v, _ = pg.decide(e2, 47000.0, 200.0, now=later)
        check("retry still replayable at 20min", v == "replay", "got %s" % v)
        v, _ = pg.decide(e2, 47000.0, 200.0, now=later + timedelta(minutes=60))
        check("retry expires on the ORIGINAL clock", v == "expired",
              "80min from orig_ts must exceed the TTL")

        # The drift baseline must stay pinned to the ORIGINAL detection
        # price. A replay rewrites detection["last_close"] to the current
        # price, so a queue that trusted that field would reset its own
        # baseline on every retry: a signal creeping 0.3% an hour would
        # clear a 0.4% gate every single time and end up miles away.
        det3 = {
            "strategy": "H-Pattern", "ticker": "BTC-USD", "direction": "long",
            "last_close": 47100.0,  # already the replayed price
        }
        det3["_orig_price"] = 47000.0  # the price the detector saw
        e3 = pg.enqueue(path, det3, "HTTP 402 again", now=NOW)
        check("enqueue pins orig_price", e3["orig_price"] == 47000.0, e3["orig_price"])
        v, why = pg.decide(e3, 47480.0, 200.0, now=NOW)
        check("drift measured from the ORIGINAL price", v == "drift",
              "1.02% from 47000 must not pass just because last_close moved")

        # A corrupt line must not take the whole queue down.
        with path.open("a") as f:
            f.write("{not json}\n")
            f.write("\n")
        # Three good entries by now (e2, e3 and the earlier one); the two
        # junk lines above must not add to that count.
        check("corrupt line skipped", len(pg.load(path)) == 3, len(pg.load(path)))

        # save() must be able to clear the queue outright.
        pg.save(path, [])
        check("save([]) empties the queue", pg.load(path) == [], "not empty")


def check_bounding() -> None:
    """The queue must not grow without limit during a long outage."""
    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / "pending_grades.jsonl"
        for i in range(pg.PENDING_MAX_ENTRIES + 25):
            pg.save(path, pg.load(path) + [{
                "orig_ts": NOW.isoformat(), "attempts": 1,
                "detection": {"strategy": "S%d" % i, "ticker": "BTC-USD",
                              "last_close": 1.0},
            }])
        n = len(pg.load(path))
        check("queue is bounded", n == pg.PENDING_MAX_ENTRIES, n)


def check_grading_failed_classifier() -> None:
    """_grading_failed must separate an outage from a real "?" verdict.

    If a genuine "?" verdict were queued, every noisy signal would be
    retried forever; if an outage were treated as a verdict, the incident
    this test exists for would go unrecorded again.
    """
    src = (REPO / "automation" / "scripts" / "live_scan.py").read_text()
    ns: dict = {}
    # Pull out just the classifier and its prefix tuple; importing
    # live_scan needs pandas, requests and a network stack.
    start = src.index("_LLM_FAILURE_PREFIXES")
    end = src.index("GRADER_NOTICE_COOLDOWN_SEC", start)
    exec(compile(src[start:end], "<classifier>", "exec"), ns)
    fn = ns["_grading_failed"]

    check("402 outage counts as failure",
          fn({"grade": "?", "confidence": 0,
              "reason": "llm: HTTP 402: insufficient_balance_error"}), "")
    check("exception counts as failure",
          fn({"grade": "?", "confidence": 0,
              "reason": "err: KeyError: choices"}), "")
    check("unparseable reply counts as failure",
          fn({"grade": "?", "confidence": 0, "reason": "no parse: think"}), "")
    check("a real ? verdict is NOT an outage",
          not fn({"grade": "?", "confidence": 0,
                  "reason": "bullish but long upper wick, low confirmation"}), "")
    check("an A grade is not an outage",
          not fn({"grade": "A", "confidence": 90, "reason": "strong"}), "")


def main() -> int:
    check_decide()
    check_queue_roundtrip()
    check_bounding()
    check_grading_failed_classifier()
    print()
    if FAILURES:
        print("FAILED (%d):" % len(FAILURES))
        for f in FAILURES:
            print("  -", f)
        return 1
    print("All pending_grades checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
