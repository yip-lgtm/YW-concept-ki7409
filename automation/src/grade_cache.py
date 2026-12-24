"""Grade cache — do not buy the same verdict twice.

Why this exists
---------------
2026-12-24: the MiniMax Token Plan window ran dry three times in two
days and every time produced the same Telegram warning. The scans were
not the problem — the *number of grading calls* was. A setup that stays
on the chart (Two-Yang on MNQ=F, Argon-Gold on GC=F) is re-detected and
re-graded by every scan for as long as the setup lasts, and the grader
has no memory of the previous answer.

Two changes cut the bill without touching a single gate:

  * this cache — a verdict that is still fresh (TTL) and still describes
    the same price (drift) is reused instead of bought again;
  * thinking="disabled" on the grading call — the grader is a
    fixed-shape judge ("GRADE: X | CONFIDENCE: n | REASON: ..."), and
    MiniMax-M3 in adaptive mode spends ~140 reasoning tokens per call
    before it answers. Measured on the real grading prompt: 505 tokens
    per call adaptive, 342 disabled, same answer format.

What this must never do
-----------------------
Reuse a verdict for a *different* question. The cache only answers for
the same strategy, ticker and direction, and only while the price has
not moved more than GRADE_CACHE_MAX_DRIFT_PCT. A different setup, a
flipped direction or a price that has run away is a different question
and gets a fresh call. The cache also never invents a verdict: an entry
exists only if the LLM actually answered.

The module is deliberately dependency-light (stdlib only) so it can be
tested without pandas, requests or an API key.
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

# How long a verdict stays reusable. Long enough to cover the gap between
# two scans of the same setup, short enough that the market can move on.
GRADE_CACHE_TTL_MIN = float(os.environ.get("GRADE_CACHE_TTL_MIN", "30"))

# Price drift tolerated between the graded price and the current price,
# as a percentage. Same spirit as pending_grades' drift gate: past this
# point the setup the detector described no longer exists.
GRADE_CACHE_MAX_DRIFT_PCT = float(os.environ.get("GRADE_CACHE_MAX_DRIFT_PCT", "0.4"))

# Bound the file. Oldest entries go first.
GRADE_CACHE_MAX_ENTRIES = int(os.environ.get("GRADE_CACHE_MAX_ENTRIES", "200"))


def _now() -> float:
    return time.time()


def key(strategy, ticker, direction) -> str:
    """The identity of a setup: same strategy, same instrument, same side."""
    d = str(direction or "").strip().lower()
    return "%s|%s|%s" % (str(strategy or ""), str(ticker or ""), d)


def load(path) -> dict:
    """Read the cache. A corrupt file is treated as an empty cache."""
    p = Path(path)
    if not p.exists():
        return {}
    try:
        data = json.loads(p.read_text(errors="replace") or "{}")
    except (json.JSONDecodeError, ValueError):
        return {}
    if not isinstance(data, dict):
        return {}
    entries = data.get("entries")
    return entries if isinstance(entries, dict) else {}


def save(path, entries: dict) -> None:
    """Write the cache. A failure to write is never fatal to a scan."""
    try:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps({
            "entries": entries,
            "saved_at": _now(),
        }, indent=2, default=str))
    except Exception:
        pass


def prune(entries: dict, now: float | None = None) -> dict:
    """Drop expired entries and cap the file size (oldest first)."""
    now = _now() if now is None else now
    ttl = GRADE_CACHE_TTL_MIN * 60
    alive = {}
    for k, v in (entries or {}).items():
        if not isinstance(v, dict):
            continue
        try:
            ts = float(v.get("ts") or 0)
        except (TypeError, ValueError):
            continue
        if now - ts <= ttl:
            alive[k] = v
    if len(alive) > GRADE_CACHE_MAX_ENTRIES:
        ordered = sorted(alive.items(), key=lambda kv: float(kv[1].get("ts") or 0))
        alive = dict(ordered[-GRADE_CACHE_MAX_ENTRIES:])
    return alive


def get(entries: dict, strategy, ticker, direction, price=None, now: float | None = None):
    """Return a reusable verdict, or None when there is none.

    A hit needs all three: the same setup, a verdict that has not
    expired, and a price that has not run away from the graded price.
    """
    now = _now() if now is None else now
    k = key(strategy, ticker, direction)
    entry = (entries or {}).get(k)
    if not isinstance(entry, dict):
        return None
    try:
        ts = float(entry.get("ts") or 0)
    except (TypeError, ValueError):
        return None
    if now - ts > GRADE_CACHE_TTL_MIN * 60:
        return None
    if price:
        try:
            graded_price = float(entry.get("price") or 0)
        except (TypeError, ValueError):
            graded_price = 0
        if graded_price > 0:
            drift_pct = abs(float(price) - graded_price) / graded_price * 100.0
            if drift_pct > GRADE_CACHE_MAX_DRIFT_PCT:
                return None
    return entry


def put(entries: dict, strategy, ticker, direction, price, grade, confidence,
        reason, now: float | None = None) -> dict:
    """Store a verdict for later reuse."""
    now = _now() if now is None else now
    entries = entries if isinstance(entries, dict) else {}
    entries[key(strategy, ticker, direction)] = {
        "grade": grade,
        "confidence": confidence,
        "reason": reason,
        "price": price,
        "ts": now,
    }
    return entries