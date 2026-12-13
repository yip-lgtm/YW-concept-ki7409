"""Pending LLM-grade queue for live_scan.

Why this exists
---------------
2026-12-13: the MiniMax Token Plan ran out mid-day. Every grading call
came back HTTP 402, llm_grade() turned that into grade "?" with
confidence 0, and each candidate was dropped with "[skip] conf 10 < 30".
llm_health_gate() did its job - the job went red and Telegram got a note -
but the signals themselves were gone. Nothing recorded them:
signals.jsonl only holds signals that fired or that were gate-blocked
*after* grading, so an ungraded candidate vanished without a trace.

The partial case matters more than the total one. When one call fails and
the rest succeed, llm_health_gate() only warns, the job stays green, and
that one signal is lost while everything looks healthy.

What this does
--------------
Failed candidates are written to pending_grades.jsonl. The next scan
hands the survivors back to the normal grading path, so a short outage
costs a delay instead of a signal.

Why replay needs two gates
--------------------------
A signal is a claim about a specific price at a specific bar.
open_live_position() fills at sig["last_close"], so replaying an old
detection verbatim would book a trade at a price the market left behind
minutes ago. That is a fabricated fill, and the easiest way to make a
losing setup look fine. Two gates stop it:

  * age   - older than PENDING_TTL_MIN => expired, never replayed.
  * drift - the price is refreshed to the current close, and the entry is
            dropped if it moved further than PENDING_DRIFT_MAX_ATR * ATR
            or PENDING_DRIFT_MAX_PCT percent. Past that point the setup
            the detector described no longer exists.

A total Token Plan outage lasts hours, longer than the TTL, so most
entries from one will expire instead of replaying. That is the intended
outcome: the queue then acts as an audit trail that says exactly how many
candidates the outage cost, instead of leaving the number unknown. Do not
widen the TTL to make a long outage "recover" - a five-hour-old detection
is not a signal any more.

A candidate that fails grading again keeps its original timestamp, so it
cannot renew its own lease by failing repeatedly.

This module is deliberately dependency-light (stdlib only) so it can be
tested without pandas, requests or an API key.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path

# Freshness. The live-scan workflow is scheduled every 15 minutes but
# GitHub throttles it to roughly every one to three hours, so a signal
# that fails once will usually be seen again in under an hour - or not
# at all.
PENDING_TTL_MIN = float(os.environ.get("PENDING_TTL_MIN", "60"))

# Price drift tolerated between detection and replay, as a multiple of
# the 5m ATR and as a percentage of price. Both are checked; whichever
# is tighter wins.
PENDING_DRIFT_MAX_ATR = float(os.environ.get("PENDING_DRIFT_MAX_ATR", "0.5"))
PENDING_DRIFT_MAX_PCT = float(os.environ.get("PENDING_DRIFT_MAX_PCT", "0.4"))

# Bound the file even if every scan fails for days. Oldest go first.
PENDING_MAX_ENTRIES = int(os.environ.get("PENDING_MAX_ENTRIES", "200"))

# Detector results carry DataFrames, which are neither JSON nor anything
# a replay needs. Drop them exactly as llm_grade() does.
_NON_SERIALISABLE = ("df_5m", "df_4h", "df_1h")


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _parse(ts) -> datetime | None:
    if not ts:
        return None
    try:
        dt = datetime.fromisoformat(str(ts).replace("Z", "+00:00"))
    except (ValueError, TypeError):
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def load(path) -> list[dict]:
    """Read the queue. A corrupt line is skipped, never fatal.

    Losing one entry is bad; refusing to scan at all is worse.
    """
    p = Path(path)
    if not p.exists():
        return []
    out: list[dict] = []
    for line in p.read_text(errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            entry = json.loads(line)
        except json.JSONDecodeError:
            continue
        # The strategy lives inside "detection", not at the top level.
        # Checking the wrong level here silently discarded every entry the
        # scan had just queued, which is how a queue can look empty while
        # working perfectly.
        det = entry.get("detection")
        if isinstance(entry, dict) and isinstance(det, dict) and det.get("strategy"):
            out.append(entry)
    return out


def save(path, entries) -> None:
    """Rewrite the queue atomically-ish.

    A truncated write would cost every pending signal, so the new content
    is staged next to the target and moved into place.
    """
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    entries = list(entries)[-PENDING_MAX_ENTRIES:]
    tmp = p.with_suffix(p.suffix + ".tmp")
    with tmp.open("w") as f:
        for entry in entries:
            f.write(json.dumps(entry, default=str) + "\n")
    tmp.replace(p)


def enqueue(path, detection: dict, reason: str, now=None) -> dict:
    """Record a candidate whose grading failed. Returns the entry.

    orig_ts is preserved across retries: a candidate that fails every
    scan must still expire on schedule rather than live forever.
    """
    now_iso = (now or _now()).isoformat()
    payload = {
        k: v for k, v in detection.items() if k not in _NON_SERIALISABLE
    }
    # The price the detector actually saw. A replay overwrites
    # detection["last_close"] with the current price, so without this the
    # drift baseline would be reset on every retry: a signal creeping 0.3%
    # each hour would pass a 0.4% gate every single time and end up miles
    # from where it was detected.
    try:
        orig_price = float(detection.get("_orig_price")
                           or payload.get("last_close") or 0)
    except (TypeError, ValueError):
        orig_price = 0.0
    entry = {
        "orig_ts": detection.get("_orig_ts") or now_iso,
        "orig_price": orig_price,
        "queued_ts": now_iso,
        "attempts": int(detection.get("_replay_attempts") or 0) + 1,
        "last_error": str(reason)[:300],
        "detection": payload,
    }
    save(path, load(path) + [entry])
    return entry


def age_minutes(entry: dict, now=None) -> float | None:
    orig = _parse(entry.get("orig_ts"))
    if orig is None:
        return None
    return ((now or _now()) - orig).total_seconds() / 60.0


def decide(entry: dict, current_price, atr, now=None) -> tuple[str, str]:
    """Classify one queued entry.

    Returns (verdict, reason) where verdict is one of:

      replay  - fresh and still near its detection price; hand it back
      expired - older than PENDING_TTL_MIN
      drift   - price moved too far; the setup is gone
      no_data - no current price to judge against, keep it queued

    Kept separate from live_scan so the rules can be tested directly.
    """
    age = age_minutes(entry, now)
    if age is None:
        return "expired", "unparseable orig_ts"
    if age < 0:
        # Clock skew. Treat a future timestamp as unusable rather than
        # as infinitely fresh.
        return "expired", "orig_ts is in the future"
    if age > PENDING_TTL_MIN:
        return "expired", "age %.0fmin > TTL %.0fmin" % (age, PENDING_TTL_MIN)

    det = entry.get("detection") or {}
    # Prefer the price recorded at detection time. Older entries written
    # before orig_price existed fall back to the detection payload.
    orig_price = entry.get("orig_price")
    if not orig_price:
        orig_price = det.get("last_close")
    try:
        orig_price = float(orig_price)
    except (TypeError, ValueError):
        orig_price = 0.0
    if orig_price <= 0:
        # Nothing to measure drift against. Replaying would open at an
        # unknown price, so refuse.
        return "expired", "no detection price"
    if current_price is None or float(current_price) <= 0:
        return "no_data", "no current price"

    current_price = float(current_price)
    drift = abs(current_price - orig_price)
    drift_pct = drift / orig_price * 100.0
    if drift_pct > PENDING_DRIFT_MAX_PCT:
        return "drift", "moved %.2f%% > %.2f%%" % (drift_pct, PENDING_DRIFT_MAX_PCT)
    try:
        atr = float(atr or 0)
    except (TypeError, ValueError):
        atr = 0.0
    if atr > 0 and drift > PENDING_DRIFT_MAX_ATR * atr:
        return "drift", "moved %.2f > %.2f ATR" % (drift / atr, PENDING_DRIFT_MAX_ATR)

    return "replay", "age %.0fmin, drift %.2f%%" % (age, drift_pct)
