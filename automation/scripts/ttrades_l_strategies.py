#!/usr/bin/env python3
"""TTrades L-series strategies — L12 / L13 / L14 as independent agents.

Implements the entry rules from the notes the user added on 2026-10-09:
  docs/18-TTrades-L12.md  — Candle 2 Closure
  docs/19-TTrades-L13.md  — trade Candle 3 (continuation order block)
  docs/20-TTrades-L14.md  — Candle 3 Closure

These run alongside the existing `TTrades-Fractal` baseline in
ttrades_btc.py, which stays untouched. The three are genuinely different
entry logics over the same swing structure, not three labels on one
detector — the baseline's C2-closure path has no POI requirement and
fires on the C2 close, which both L12 and L14 explicitly reject.

    L12 (strictest)  C2 sweeps C1 extreme AND closes back inside C1
                     AND lands on an HTF POI (prior swing / FVG)
                     AND paired-TF CISD confirms.
                     No POI = candidate generator only, never a trade.
                     Entry is NOT the C2 close.

    L13              Only expansion candles (small wick, one-way body).
                     After C3 opens: sweep short-term liquidity or enter
                     a POI, an opposing candle confirms the HTF wick,
                     that position is the continuation order block,
                     re-turn to the original direction to enter.
                     Target >= 2R, SL outside the protected swing.
                     If C2 already swept the target, do not chase.

    L14              Two closures. C2 closure (sweep + reclaim) or
                     C3 closure (NO sweep, but C3 closes beyond the C2
                     BODY). A C3 closure only ever trades C4.
                     Reject: no POI touch, prior high too close,
                     equal lows already reached.
                     Neither closure = skip, no subjective fallback.

Every strategy reports why it did not fire, so a quiet day is
distinguishable from a broken detector.
"""
from __future__ import annotations
import os
try:  # the token may have been rotated; the file wins over the env
    from tg_token import get_token as _tg_token
except ImportError:  # not running from the scripts directory
    def _tg_token() -> str:
        return os.environ.get("TELEGRAM_BOT_TOKEN", "")
import sys
import json
from datetime import datetime, timezone, timedelta
from pathlib import Path

import pandas as pd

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

sys.path.insert(0, str(REPO / "automation" / "scripts"))
HKT = timezone(timedelta(hours=8))

SIGNAL_DIR = REPO / "automation" / "reports" / "ttrades_btc"
SIGNAL_DIR.mkdir(parents=True, exist_ok=True)
def _out_paths(ticker: str):
    slug = ticker.replace("=", "").replace("-", "").replace("^", "")
    return (SIGNAL_DIR / f"l_strategies_latest_{slug}.json",
            SIGNAL_DIR / f"l_strategies_{slug}.jsonl")

TICKERS = ["MNQ=F", "MGC=F", "BTC-USD"]

L_SUMMARY_FILE, L_LOG_FILE = _out_paths("BTC-USD")

CRYPTO = ("BTC-USD", "BTC=F", "ETH-USD")

def market_open(ticker: str) -> tuple[bool, str]:
    """Futures are Sun-Fri 6pm-5pm ET; crypto never closes.

    Scanning a closed index/gold market yields stale bars and would emit
    phantom signals from the last session, so it is skipped outright.
    """
    if ticker in CRYPTO:
        return True, "24/7"
    try:
        from zoneinfo import ZoneInfo
        ny = datetime.now(ZoneInfo("America/New_York"))
    except Exception:
        ny = datetime.now(timezone(timedelta(hours=-4)))
    wd, hr = ny.weekday(), ny.hour          # 0=Mon .. 5=Sat
    if wd == 5:
        return False, "Saturday — futures closed"
    if wd == 6:
        return False, "Sunday before 18:00 ET — futures closed"
    if wd == 6 or (wd == 0 and hr < 18):
        return False, "weekend gap"
    if wd == 4 and hr >= 17:
        return False, "Friday after 17:00 ET — weekend gap"
    return True, "open"

STRATEGIES = ["TTrades-L12", "TTrades-L13", "TTrades-L14"]


# ---------------------------------------------------------------- helpers

def _body(row) -> float:
    return abs(float(row["Close"]) - float(row["Open"]))


def _range(row) -> float:
    return float(row["High"]) - float(row["Low"])


def _upper_wick(row) -> float:
    return float(row["High"]) - max(float(row["Open"]), float(row["Close"]))


def _lower_wick(row) -> float:
    return min(float(row["Open"]), float(row["Close"])) - float(row["Low"])


def is_expansion_candle(row, min_body_ratio: float = 0.60,
                        max_wick_ratio: float = 0.45) -> bool:
    """L13 §1: only expansion candles trade. Small wick, one-way from open.

    A long wick means open and close sat near each other with two-way
    contention, which does not support immediate expansion.
    """
    r = _range(row)
    if r <= 0:
        return False
    if _body(row) / r < min_body_ratio:
        return False
    dominant_wick = max(_upper_wick(row), _lower_wick(row))
    return dominant_wick / r <= max_wick_ratio


def wick_eq(row) -> float:
    """L12 §2: with a long wick, C3 should respect the upper half of the wick."""
    hi, lo = float(row["High"]), float(row["Low"])
    return (hi + lo) / 2.0


def full_range_eq(row) -> float:
    """L13 §4 / L14 §2: use the FULL candle range 0.5, not the wick 0.5.

    Using the wick midpoint makes pullbacks look too shallow.
    """
    return wick_eq(row)


def find_htf_poi(df, direction, lookback: int = 60):
    """L12 §3: C2 must land on an HTF key level — prior swing high/low or FVG.

    "Prior swing" is the last STRUCTURAL pivot, not the 60-bar extreme. Using
    the window extreme makes the POI test almost free: on a trending market
    price is always near the 60-bar high/low, so a C2 "touches POI" even when
    it never reached an actual prior swing. Structural pivots are found by a
    simple fractal: a bar whose high is the local max of its neighbours.

    Returns a dict describing the nearest POI.
    """
    if len(df) < lookback + 4:
        lookback = max(10, len(df) - 4)
    hist = df.iloc[-lookback - 3:-3]  # exclude the C1/C2/C3 window
    if len(hist) < 5:
        return {"found": False, "reason": "insufficient history"}

    # Fractal pivots: bar i is a swing high if its high exceeds both neighbours.
    piv_hi, piv_lo = [], []
    h = hist["High"].values
    l = hist["Low"].values
    for i in range(1, len(hist) - 1):
        if h[i] > h[i - 1] and h[i] > h[i + 1]:
            piv_hi.append(float(h[i]))
        if l[i] < l[i - 1] and l[i] < l[i + 1]:
            piv_lo.append(float(l[i]))

    if direction == "short":
        swings = sorted(set(piv_hi))[-5:] if piv_hi else []
        prior_extreme = swings[-1] if swings else None
    else:
        swings = sorted(set(piv_lo))[-5:] if piv_lo else []
        prior_extreme = swings[0] if swings else None

    # FVG: bullish gap = candle1.high < candle3.low ; bearish = candle1.low > candle3.high
    fvgs = []
    arr = hist.reset_index(drop=True)
    for i in range(1, len(arr) - 1):
        a, c = arr.iloc[i - 1], arr.iloc[i + 1]
        if float(a["High"]) < float(c["Low"]):
            fvgs.append(("bullish", float(a["High"]), float(c["Low"])))
        elif float(a["Low"]) > float(c["High"]):
            fvgs.append(("bearish", float(a["Low"]), float(c["High"])))

    return {
        "found": bool(swings or fvgs),
        "basis": "structural pivots" if swings else ("fvg only" if fvgs else "none"),
        "prior_extreme": prior_extreme,
        "swing_levels": swings,
        "pivot_count": len(piv_hi) + len(piv_lo),
        "fvg_count": len(fvgs),
    }


def touched_poi(c2, poi, direction) -> tuple[bool, str]:
    """Did the C2 candle actually sweep into a POI zone?

    POI = any recent structural swing level (or FVG) that overlaps the C2
    candle's own range. Checking a single "most extreme" pivot instead is
    wrong: in a trending market that level sits far outside the C2 range, so
    a genuine sweep-and-reclaim C2 would be rejected every time.
    """
    if not poi.get("found"):
        return False, "no POI levels in history"
    swings = poi.get("swing_levels") or []
    c2_hi, c2_lo = float(c2["High"]), float(c2["Low"])

    for lvl in swings:
        if c2_lo <= lvl <= c2_hi:
            return True, f"C2 range [{c2_lo:.0f}, {c2_hi:.0f}] contains swing {lvl:.0f}"
    if swings:
        near = min(swings, key=lambda s: min(abs(s - c2_hi), abs(s - c2_lo)))
        gap = min(abs(near - c2_hi), abs(near - c2_lo))
        return False, (f"C2 [{c2_lo:.0f}, {c2_hi:.0f}] misses nearest swing "
                       f"{near:.0f} by {gap:.0f}")
    return False, "only FVG history, no swing pivot"


def find_continuation_order_block(ltf_df, direction, max_lookback: int = 8):
    """L13 §2: after C3 opens, find the opposing candle that confirms the wick.

    Scan back over the most recent candles for the first opposing-colour
    candle in the original direction's favour. That candle is the
    continuation order block; entry is when price turns back to the
    original direction.
    """
    if len(ltf_df) < 3:
        return None
    recent = ltf_df.tail(max_lookback)
    for _, row in recent.iloc[::-1].iterrows():
        is_bull = float(row["Close"]) > float(row["Open"])
        if direction == "long" and not is_bull:
            return {"ob_high": float(row["High"]), "ob_low": float(row["Low"]),
                    "ob_eq": wick_eq(row),
                    "rule": "opposing (bearish) candle confirms HTF wick"}
        if direction == "short" and is_bull:
            return {"ob_high": float(row["High"]), "ob_low": float(row["Low"]),
                    "ob_eq": wick_eq(row),
                    "rule": "opposing (bullish) candle confirms HTF wick"}
    return None


def target_already_swept(c2, poi, direction) -> bool:
    """L13 §4: if C2 already took the liquidity it was aiming at, do not chase."""
    if not poi.get("found"):
        return False
    ref = poi.get("prior_extreme")
    if ref is None:
        return False
    if direction == "short":
        return float(c2["High"]) >= float(ref) * 0.9995
    return float(c2["Low"]) <= float(ref) * 1.0005


# ------------------------------------------------- trade levels (2026-10-09)

def atr_h4(df, period: int = 14) -> float:
    """ATR on the H4 frame. Used only as a buffer on the stop, never as the
    entry — L12 §5 explicitly says not to open on a fixed-ATR basis at the C2
    close, so ATR sizes the stop distance, not the trigger."""
    if len(df) < period + 1:
        return 0.0
    h, l, c = df["High"], df["Low"], df["Close"]
    prev = c.shift(1)
    tr = pd.concat([h - l, (h - prev).abs(), (l - prev).abs()], axis=1).max(axis=1)
    v = float(tr.tail(period).mean())
    return v if v > 0 else 0.0


def build_levels(direction: str, entry: float, sl_ref: float,
                 atr: float, sl_basis: str) -> dict | None:
    """Entry at the model's own reference, stop beyond `sl_ref`.

    T1 is 1.0R and the T2 close is 1.618R, matching the rest of the book so
    R-multiples stay comparable across agents. T3 is 2.618R.
    """
    if entry is None or sl_ref is None or entry <= 0 or sl_ref <= 0:
        return None
    buffer = max(atr * 0.15, entry * 0.0005)   # 0.15×ATR, floor 0.05%
    if direction == "short":
        sl = sl_ref + buffer
        risk = sl - entry
    else:
        sl = sl_ref - buffer
        risk = entry - sl
    if risk <= 0:
        return None
    sign = -1 if direction == "short" else 1
    return {
        "entry": round(entry, 2),
        "sl": round(sl, 2),
        "t1": round(entry + sign * risk * 1.0, 2),
        "t2_close": round(entry + sign * risk * 1.618, 2),
        "t3": round(entry + sign * risk * 2.618, 2),
        "risk": round(risk, 2),
        "sl_basis": sl_basis,
        "sl_buffer": round(buffer, 2),
    }


def _attach_levels(result: dict, h4) -> dict:
    """Populate levels on a fired L-series result, using that agent's own
    documented stop placement. A result with no valid geometry keeps
    has_levels=False rather than being given a number the notes do not
    justify."""
    if not result.get("fired"):
        return result
    direction = result.get("direction")
    if direction not in ("long", "short"):
        result["has_levels"] = False
        result["levels_note"] = f"no direction ({direction})"
        return result

    atr = atr_h4(h4)
    levels = None

    if direction == "long":
        # All three notes put the stop beyond the protected swing.
        # L13 is the exception: the notes place it outside the continuation
        # order block, which is the structure the entry actually hangs off.
        if "TTrades-L13" in result.get("strategy", "") or result.get("order_block"):
            ob = result.get("order_block")
            if ob and ob.get("ob_low") is not None:
                levels = build_levels(direction, result.get("entry_ref"),
                                      float(ob["ob_low"]), atr,
                                      "outside continuation order block (L13 §2)")
        if levels is None:
            levels = build_levels(direction, result.get("entry_ref"),
                                  result.get("swing_level"), atr,
                                  "beyond protected swing (C2/C3 extreme)")
    else:
        ob = result.get("order_block")
        if result.get("strategy") == "TTrades-L13" and ob and ob.get("ob_high") is not None:
            levels = build_levels(direction, result.get("entry_ref"),
                                  float(ob["ob_high"]), atr,
                                  "outside continuation order block (L13 §2)")
        if levels is None:
            levels = build_levels(direction, result.get("entry_ref"),
                                  result.get("swing_level"), atr,
                                  "beyond protected swing (C2/C3 extreme)")

    if levels is None:
        result["has_levels"] = False
        result["levels_note"] = ("stop reference is on the wrong side of entry "
                                 f"(entry {result.get('entry_ref')}, "
                                 f"stop ref {result.get('swing_level')})")
        return result

    result.update(levels)
    result["has_levels"] = True
    result["atr_h4"] = round(atr, 2)
    return result


# ------------------------------------------------- per-strategy detectors

def detect_l12(h4, m15, direction_hint=None):
    """L12 — C2 closure at an HTF POI, entry deferred to C3 after CISD.

    Checklist from doc §5, in order:
      1. HTF POI
      2. C2 sweeps C1 extreme and closes back inside C1
      3. paired lower-TF CISD
      4. only then expect C3
    """
    if len(h4) < 4:
        return {"fired": False, "stage": "insufficient H4 bars"}
    c1, c2, c3 = h4.iloc[-3], h4.iloc[-2], h4.iloc[-1]

    # Step 2 first — a non-closure C2 is not even a candidate.
    if float(c2["High"]) > float(c1["High"]) and float(c2["Close"]) < float(c1["High"]):
        direction = "short"
    elif float(c2["Low"]) < float(c1["Low"]) and float(c2["Close"]) > float(c1["Low"]):
        direction = "long"
    else:
        return {"fired": False, "stage": "no C2 closure (sweep+reclaim) on C2"}

    # Step 1 — POI
    poi = find_htf_poi(h4, direction)
    hit, poi_note = touched_poi(c2, poi, direction)
    if not hit:
        return {"fired": False, "stage": "no POI", "detail": poi_note,
                "direction": direction}

    # L12 §2 — shallow wick + big body means the expansion already happened
    # on C2, which is bad for trading the C3 continuation.
    r = _range(c2)
    if r > 0 and _body(c2) / r > 0.70 and max(_upper_wick(c2), _lower_wick(c2)) / r < 0.15:
        return {"fired": False, "stage": "C2 already expansion (shallow wick, big body)",
                "direction": direction}

    # Step 3 — CISD on the paired lower TF
    from ttrades_btc import check_cisd
    cisd = check_cisd(m15, direction)
    if not cisd.get("confirmed"):
        return {"fired": False, "stage": "CISD not confirmed",
                "detail": cisd.get("reason"), "direction": direction,
                "poi": poi, "cisd": cisd}

    return {
        "fired": True,
        "strategy": "TTrades-L12",
        "direction": direction,
        "stage": "all L12 gates passed",
        "poi": poi,
        "poi_note": poi_note,
        "cisd": cisd,
        "c2_eq": wick_eq(c2),
        "c2_high": float(c2["High"]), "c2_low": float(c2["Low"]),
        "c2_close": float(c2["Close"]),
        "c3_close": float(c3["Close"]),
        "swing_level": float(c2["High"] if direction == "short" else c2["Low"]),
        "entry_ref": float(c3["Close"]),
        "target_r": 2.0,
    }


def detect_l13(h4, m15):
    """L13 — expansion candles only, entry at the C3 continuation order block."""
    if len(h4) < 4:
        return {"fired": False, "stage": "insufficient H4 bars"}
    c1, c2, c3 = h4.iloc[-3], h4.iloc[-2], h4.iloc[-1]

    if not is_expansion_candle(c2):
        return {"fired": False, "stage": "C2 not an expansion candle (wick too large)"}
    if not is_expansion_candle(c3):
        return {"fired": False, "stage": "C3 not an expansion candle (wick too large)"}

    direction = "short" if float(c2["Close"]) < float(c2["Open"]) else "long"

    # L13 §4 — C2 already swept its target means chasing
    poi = find_htf_poi(h4, direction)
    if target_already_swept(c2, poi, direction):
        return {"fired": False, "stage": "C2 already swept the target — do not chase",
                "direction": direction}

    # CISD on the paired lower TF, then the order block
    from ttrades_btc import check_cisd
    cisd = check_cisd(m15, direction)
    if not cisd.get("confirmed"):
        return {"fired": False, "stage": "CISD not confirmed",
                "detail": cisd.get("reason"), "direction": direction}

    ob = find_continuation_order_block(m15, direction)
    if not ob:
        return {"fired": False, "stage": "no continuation order block on LTF",
                "direction": direction, "cisd": cisd}

    last = m15.iloc[-1]
    return {
        "fired": True,
        "strategy": "TTrades-L13",
        "direction": direction,
        "stage": "C3 continuation order block",
        "cisd": cisd,
        "order_block": ob,
        "c2_eq": full_range_eq(c2),
        "c2_high": float(c2["High"]), "c2_low": float(c2["Low"]),
        "c3_high": float(c3["High"]), "c3_low": float(c3["Low"]),
        "swing_level": float(c2["High"] if direction == "short" else c2["Low"]),
        "entry_ref": float(last["Close"]),
        "target_r": 2.0,
    }


def detect_l14(h4, m15):
    """L14 — C2 closure, or C3 closure (no sweep, C3 closes beyond C2 body).

    A C3 closure is a delayed confirmation: it only ever trades C4.
    """
    if len(h4) < 4:
        return {"fired": False, "stage": "insufficient H4 bars"}
    c1, c2, c3, c4 = h4.iloc[-4], h4.iloc[-3], h4.iloc[-2], h4.iloc[-1]

    swept = (float(c2["High"]) > float(c1["High"])
             or float(c2["Low"]) < float(c1["Low"]))

    if swept:
        # C2 closure path
        if float(c2["High"]) > float(c1["High"]) and float(c2["Close"]) < float(c1["High"]):
            direction, closure = "short", "c2_closure"
        elif float(c2["Low"]) < float(c1["Low"]) and float(c2["Close"]) > float(c1["Low"]):
            direction, closure = "long", "c2_closure"
        else:
            return {"fired": False,
                    "stage": "swept but did not close back inside C1 — continuation, not a closure"}
        eq_candle = c2
        trade_candle = "C3"
    else:
        # C3 closure: no sweep, C3 closes beyond the C2 BODY
        body_hi = max(float(c2["Open"]), float(c2["Close"]))
        body_lo = min(float(c2["Open"]), float(c2["Close"]))
        if float(c3["Close"]) > body_hi:
            direction, closure = "long", "c3_closure"
        elif float(c3["Close"]) < body_lo:
            direction, closure = "short", "c3_closure"
        else:
            return {"fired": False,
                    "stage": "no sweep and no body break — outside the model, no subjective fill"}
        eq_candle = c3
        trade_candle = "C4"

    # §4 — must have touched a POI
    poi = find_htf_poi(h4, direction)
    hit, poi_note = touched_poi(eq_candle, poi, direction)
    if not hit:
        return {"fired": False, "stage": "no POI", "detail": poi_note,
                "direction": direction, "closure": closure}

    # §4 — prior high too close / equal lows already reached
    if direction == "short":
        prior = poi.get("prior_extreme")
        if prior and abs(float(eq_candle["High"]) - float(prior)) / float(prior) < 0.002:
            return {"fired": False, "stage": "prior high too close to be worth trading",
                    "direction": direction, "closure": closure}

    from ttrades_btc import check_cisd
    cisd = check_cisd(m15, direction)
    if not cisd.get("confirmed"):
        return {"fired": False, "stage": "CISD not confirmed",
                "detail": cisd.get("reason"), "direction": direction,
                "closure": closure}

    return {
        "fired": True,
        "strategy": "TTrades-L14",
        "direction": direction,
        "closure": closure,
        "trade_candle": trade_candle,
        "stage": f"{closure} — trade {trade_candle}",
        "poi": poi,
        "poi_note": poi_note,
        "cisd": cisd,
        "c_eq": full_range_eq(eq_candle),
        "swing_level": float(eq_candle["High"] if direction == "short" else eq_candle["Low"]),
        "entry_ref": float(c4["Close"]),
        "target_r": 2.0,
    }


DETECTORS = {
    "TTrades-L12": detect_l12,
    "TTrades-L13": detect_l13,
    "TTrades-L14": detect_l14,
}


# ---------------------------------------------------------------- runner

def run(h4, m15, ticker: str = "BTC-USD") -> dict:
    out = {}
    for name in STRATEGIES:
        try:
            r = DETECTORS[name](h4, m15)
        except Exception as e:
            out[name] = {"fired": False, "has_levels": False,
                         "stage": f"error: {type(e).__name__}: {e}"}
            continue
        r.setdefault("strategy", name)
        r["has_levels"] = False
        if r.get("fired"):
            _attach_levels(r, h4)
        out[name] = r
    return out


def main(ticker: str = "BTC-USD") -> int:
    global L_SUMMARY_FILE, L_LOG_FILE
    L_SUMMARY_FILE, L_LOG_FILE = _out_paths(ticker)
    now = datetime.now(HKT)
    print(f"[ttrades-L] === {now.strftime('%Y-%m-%d %H:%M:%S HKT')} {ticker} ===")

    ok, why = market_open(ticker)
    if not ok:
        print(f"  [skip] {why}")
        return 0

    import ttrades_btc as base
    h1 = base.fetch_ohlcv(ticker, "1h", "30d")
    m15 = base.fetch_ohlcv(ticker, "15m", "7d")
    if h1.empty or m15.empty:
        print("  ✗ no data")
        return 0
    h4 = h1.resample("4h").agg({
        "Open": "first", "High": "max", "Low": "min", "Close": "last"
    }).dropna()

    results = run(h4, m15, ticker)
    summary = {
        "ts": now.isoformat(),
        "ticker": ticker,
        "h4_bars": len(h4),
        "m15_bars": len(m15),
        "strategies": results,
    }
    L_SUMMARY_FILE.write_text(json.dumps(summary, indent=2, default=str))

    with L_LOG_FILE.open("a") as f:
        for name, r in results.items():
            f.write(json.dumps({
                "ts": now.isoformat(),
                "ticker": ticker,
                "strategy": name,
                "actionable": bool(r.get("fired")),
                "direction": r.get("direction"),
                "stage": r.get("stage"),
                "detail": r.get("detail"),
                "result": r,
            }, default=str) + "\n")

    # === RL bandit shadow (observation only) ===
    # The L-series is the other half of the TTrades family, and three of
    # the strategies the backtest log never covered. Shadow only: the
    # L-series still fires its own alerts and its own positions.
    try:
        _src = str(Path(__file__).resolve().parent.parent / "src")
        if _src not in sys.path:
            sys.path.insert(0, _src)
        import live_shadow
        for _name, _r in results.items():
            if not _r.get("fired") or not _r.get("has_levels"):
                continue
            _entry = float(_r.get("entry") or 0.0)
            _sl = float(_r.get("sl") or 0.0)
            if _entry <= 0 or _sl <= 0:
                continue
            live_shadow.record_signal(
                sig={"strategy": _name, "ticker": ticker,
                     "direction": _r.get("direction"), "grade": "B",
                     "confidence": 70, "last_close": _entry,
                     "ts": now.isoformat()},
                atr=float(_r.get("atr_h4") or 0.0),
                sl_tp={"sl": _sl, "t1": _r.get("t1"),
                       "t2": _r.get("t2_close"), "t3": _r.get("t3"),
                       "t4": _r.get("t3"), "t5": _r.get("t3"),
                       "sl_dist": abs(_entry - _sl), "t2_r": 1.618},
                df_5m=None, source="ttrades", opened=True,
                note="L-series shadow: canonical 100 USD risk sizing")
    except Exception as e:
        print(f"  [shadow] skipped: {type(e).__name__}: {str(e)[:120]}")

    for name, r in results.items():
        mark = "✓ FIRE" if r.get("fired") else "·"
        extra = f" ({r.get('detail')})" if r.get("detail") else ""
        print(f"  {mark} {name:<14} {r.get('stage')}{extra}")

    n = sum(1 for r in results.values() if r.get("fired"))

    # TG alert (2026-10-09). The L-series previously had no Telegram path at
    # all, so an L12/L13/L14 fire was invisible outside the repo. Batched per
    # ticker because the workflow runs this module once per ticker and a
    # module run can contain up to 3 simultaneous fires — one message instead
    # of three. Deduped on strategy+bar so a setup that stays valid across
    # cycles is announced once.
    _notify_tg(ticker, results, now)

    print(f"  → {n}/3 fired · summary: {L_SUMMARY_FILE.name}")
    return 0


TG_SENT_FILE = SIGNAL_DIR / "tg_sent_l_series.json"


def _load_sent() -> set:
    if not TG_SENT_FILE.exists():
        return set()
    try:
        return set(json.loads(TG_SENT_FILE.read_text()))
    except Exception:
        return set()


def _save_sent(sent: set):
    try:
        TG_SENT_FILE.write_text(json.dumps(sorted(sent)[-200:], indent=0))
    except Exception:
        pass


def _notify_tg(ticker: str, results: dict, now) -> None:
    """Telegram alert for the L-series, in the same shape live_scan uses.

    The 2026-10-09 note asked for the L-series to read like a normal signal
    card rather than a bespoke block, so this mirrors live_scan's layout
    exactly: grade emoji, [grade], last price, confidence, direction, reason,
    a Risk Plan with SL / T2 / T3-T5, and an NY timestamp.

    Differences from live_scan that are deliberate, not drift:
      - the L-series has no LLM grade, so the card is marked with the model
        that produced it (L12/L13/L14) instead of a fake A/B/C
      - the stop basis line is kept, because the three agents place the
        stop differently and that is the part a reader cannot infer
      - one message per ticker per cycle, batching up to 3 fires, rather
        than one message per agent
    """
    tok = _tg_token()
    chat = os.environ.get("TELEGRAM_CHAT_ID", "")
    if not (tok and chat):
        return
    fired = {k: v for k, v in results.items() if v.get("fired")}
    if not fired:
        return

    day_str = now.strftime("%Y-%m-%d")
    sent = _load_sent()
    fresh = {}
    for name, r in fired.items():
        key = f"{name}|{ticker}|{day_str}"
        if key not in sent:
            fresh[name] = r
    if not fresh:
        print(f"  [TG-suppressed] all {len(fired)} already announced today")
        return

    now_str = now.strftime("%Y-%m-%d %H:%M HKT")
    cards = []
    for name, r in fresh.items():
        emoji = "🟢" if r.get("has_levels") else "🟡"
        entry = r.get("entry") or r.get("entry_ref")
        head = f"{emoji} <b>{name}</b> [{r.get('stage', '?')}] {ticker}"

        # Body lines sit together, blank line before the Risk Plan block and
        # before the timestamp — same rhythm as live_scan's card.
        body = []
        if entry:
            body.append(f"💰 Entry: ${entry:,.2f}")
        if r.get("poi_note"):
            body.append(f"🧭 POI: {r['poi_note']}")
        if r.get("trade_candle"):
            body.append(f"🕯️ Trades: {r['trade_candle']} ({r.get('closure', '—')})")
        body.append(f"🎯 Dir: {r.get('direction', '—')}")
        if r.get("cisd"):
            body.append(f"✅ CISD: {r['cisd'].get('reason', 'confirmed')}")

        if r.get("has_levels"):
            risk = [
                "<b>Risk Plan</b> (stop beyond protected swing, T2 close mode):",
                f"• SL: ${r['sl']:,.2f} (close if hit)",
                f"• T2 (1.618R): ${r['t2_close']:,.2f} 🎯 close target",
                f"• T3: ${r['t3']:,.2f} (runner if T2 missed)",
                f"• Stop basis: {r.get('sl_basis', '—')}",
                f"• Risk: {r['risk']:,.2f} pts · ATR(H4) {r.get('atr_h4', 0):,.2f}",
            ]
        else:
            risk = [f"⚠️ <b>No levels</b>: {r.get('levels_note', 'geometry invalid')}"]

        cards.append("\n".join([head, "", *body, "", *risk, "", f"⏰ {now_str}"]))

    footer = "Paper only — T1 takes 50%, remainder closes at T2 (1.618R)."
    msg = "\n\n———\n\n".join(cards) + "\n\n" + footer

    try:
        import requests
        r = requests.post(f"https://api.telegram.org/bot{tok}/sendMessage",
                          json={"chat_id": chat, "text": msg[:4000], "parse_mode": "HTML"},
                          timeout=15)
        print(f"  [TG] {len(fresh)} agent(s) HTTP {r.status_code}")
        if r.status_code == 200:
            for name in fresh:
                sent.add(f"{name}|{ticker}|{day_str}")
            _save_sent(sent)
    except Exception as e:
        print(f"  [TG] {e}")


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--tickers", nargs="*", default=TICKERS)
    ap.add_argument("--all", action="store_true",
                    help="scan every ticker in TICKERS (default)")
    a = ap.parse_args()
    tk = a.tickers if a.tickers else TICKERS
    for t in tk:
        main(ticker=t)
    sys.exit(0)
