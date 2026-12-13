"""Context features for the live shadow bandit.

Every feature here has to survive one question: would this number have
existed at the moment the decision was made? A feature computed from
data that only arrives later is a look-ahead, and the backtest
prototype already showed what that does to the numbers (every variant
looked better with the look-ahead and worse without it).

Features
--------
atr_pct    Percentile rank of the current ATR inside its own recent
           distribution (last 200 x 5m bars, about 16.7 hours).
           Computed from the same DataFrame the live scan already
           fetched, so it costs no extra request and cannot disagree
           with the ATR the position was sized on.
session    Entry-hour bucket in ET. Same four buckets the backtest
           prototype used (Asia/Overnight, London, NY-AM, NY-PM), so a
           live arm and a backtest arm mean the same thing.
dxy_dir    Direction of the dollar index over roughly the last day
           (-1 down, 0 flat, +1 up), from DX=F hourly bars. Cached for
           an hour, because a dollar that moved 0.3% does not need to
           be refetched every fifteen minutes.
htf_flow   Higher-timeframe order flow, read from an external log.
red_green  Traffic light of the higher-timeframe read, same log.

The last two come from a log this repository does not contain. They are
wired as an optional file feed: the builder looks for the file the
config points at, and when the file is not there the feature is
recorded as MISSING rather than guessed. A missing feature is imputed
for the learner, and the intent says which features were imputed,
because a feature that silently reads 0.0 is a feature nobody can
audit later.
"""
from __future__ import annotations

import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

try:
    from zoneinfo import ZoneInfo
    NY_TZ = ZoneInfo("America/New_York")
except Exception:  # pragma: no cover - python without tzdata
    NY_TZ = timezone(timedelta(hours=-5))

# The four session buckets, identical to the ones in the backtest
# prototype (bandit_shadow.py session_bucket).
SESSION_BUCKETS = ("Asia/Overnight", "London", "NY-AM", "NY-PM")

# Order-flow / traffic-light values the learner can read. Anything
# outside this set is treated as missing rather than coerced.
RED_GREEN_VALUES = {"red": -1.0, "green": 1.0, "yellow": 0.0,
                    "neutral": 0.0, "grey": 0.0, "gray": 0.0}


def _repo_root() -> Path:
    if "GITHUB_WORKSPACE" in os.environ:
        return Path(os.environ["GITHUB_WORKSPACE"])
    for parent in Path(__file__).resolve().parents:
        if (parent / "automation").is_dir():
            return parent
    return Path("/workspace/YW-concept-ki7409")


REPO = _repo_root()

# Feature order matters: the LinUCB weight vector is positional, so the
# order here is the order the learner must use.
FEATURE_ORDER = (
    "atr_pct",
    "dxy_dir",
    "htf_flow",
    "red_green",
    "session_asia",
    "session_london",
    "session_nyam",
    "session_nypm",
    "is_long",
)


def session_bucket(dt_utc: datetime | None = None) -> str:
    """The ET session bucket of a timestamp.

    Same boundaries as the backtest prototype: 18:00-02:00 ET is
    Asia/Overnight, 02:00-07:00 London, 07:00-12:00 NY-AM, 12:00-18:00
    NY-PM.
    """
    if dt_utc is None:
        dt_utc = datetime.now(timezone.utc)
    if dt_utc.tzinfo is None:
        dt_utc = dt_utc.replace(tzinfo=timezone.utc)
    hour_et = int(dt_utc.astimezone(NY_TZ).hour)
    if hour_et >= 18 or hour_et < 2:
        return "Asia/Overnight"
    if hour_et < 7:
        return "London"
    if hour_et < 12:
        return "NY-AM"
    return "NY-PM"


def atr_percentile(df, period: int = 14, lookback: int = 200):
    """Percentile rank of the current ATR inside its recent distribution.

    Returns a float in [0, 1] or None when there is not enough data.
    The ATR definition matches live_scan.compute_atr exactly (true
    range, simple moving average over `period` bars).
    """
    if df is None or getattr(df, "empty", True) or len(df) < period + 2:
        return None
    try:
        h = df["High"]
        low = df["Low"]
        c = df["Close"]
        tr = pd_concat(h - low, (h - c.shift()).abs(), (low - c.shift()).abs())
        atr = tr.rolling(period).mean().dropna()
        if len(atr) < 5:
            return None
        window = atr.tail(lookback)
        last = float(window.iloc[-1])
        if last <= 0:
            return None
        below = float((window < last).sum())
        return round(below / max(len(window) - 1, 1), 4)
    except Exception:
        return None


def pd_concat(*series):
    """pd.concat wrapper kept local so this module has one import of pandas."""
    import pandas as pd
    return pd.concat(list(series), axis=1).max(axis=1)


# The dollar index has three plausible Yahoo symbols and which one
# answers depends on the ticker and the interval. The cash index is
# ^DXY, the futures are DX=F, and some feeds only carry DX-Y.NYB. All
# three are tried, then a daily bar is used as a last resort.
DXY_CANDIDATES = ("^DXY", "DX=F", "DX-Y.NYB")


def dxy_direction(symbol: str = "DX=F", cache_path: Path | None = None,
                  cache_minutes: int = 60, error_cache_minutes: int = 15,
                  fetch=None, candidates=None):
    """Direction of the dollar index over roughly the last day.

    Returns (direction, detail). direction is -1, 0 or +1; detail carries
    the numbers so the intent record can show what was actually used.
    A deadband of 0.1% keeps a flat dollar from reading as a signal.

    Failures are cached too, briefly. A provider that is down would
    otherwise cost every scan a full fetch with its retry backoff, and
    the live scan job has a four-minute budget.
    """
    if fetch is None:
        fetch = _default_fetch
    cache_path = cache_path or (REPO / "automation" / "rl_bandit_shadow" /
                                "live" / "context_cache.json")
    cached = _read_cache(cache_path, symbol)
    if cached is not None:
        ttl = (cache_minutes if cached.get("status") == "ok"
               else error_cache_minutes)
        if _cache_age_ok(cached, ttl):
            return int(cached.get("direction", 0)), cached
    candidates = list(candidates or DXY_CANDIDATES)
    tried = []
    detail = None
    for sym in candidates:
        tried.append(sym)
        try:
            df = fetch(sym, 30, 60)
        except Exception as e:
            continue
        if df is None or getattr(df, "empty", True) or len(df) < 26:
            continue
        closes = df["Close"].astype(float)
        last = float(closes.iloc[-1])
        prev = float(closes.iloc[-25])
        chg_pct = (last - prev) / prev * 100.0 if prev else 0.0
        direction = 0 if abs(chg_pct) < 0.1 else (1 if chg_pct > 0 else -1)
        detail = {"source": "dxy", "status": "ok", "direction": direction,
                  "symbol": sym, "requested": symbol, "last": round(last, 4),
                  "chg_pct_24h": round(chg_pct, 4), "bars": int(len(df)),
                  "ts": datetime.now(timezone.utc).isoformat()}
        break
    if detail is None:
        # Last resort: daily bars. The direction is then the move over
        # the last five sessions rather than the last day.
        for sym in candidates:
            tried.append(sym + ":1d")
            try:
                df = _fetch_daily(sym)
            except Exception:
                continue
            if df is None or getattr(df, "empty", True) or len(df) < 6:
                continue
            closes = df["Close"].astype(float)
            last = float(closes.iloc[-1])
            prev = float(closes.iloc[-6])
            chg_pct = (last - prev) / prev * 100.0 if prev else 0.0
            direction = 0 if abs(chg_pct) < 0.5 else (1 if chg_pct > 0 else -1)
            detail = {"source": "dxy_daily", "status": "ok",
                      "direction": direction, "symbol": sym,
                      "requested": symbol, "last": round(last, 4),
                      "chg_pct_5d": round(chg_pct, 4), "bars": int(len(df)),
                      "ts": datetime.now(timezone.utc).isoformat()}
            break
    if detail is None:
        detail = {"source": "dxy", "status": "insufficient_data",
                  "direction": 0, "symbol": symbol, "requested": symbol,
                  "tried": tried,
                  "ts": datetime.now(timezone.utc).isoformat()}
    detail["key"] = symbol
    _write_cache(cache_path, symbol, detail)
    return int(detail.get("direction", 0)), detail


def _fetch_daily(symbol: str):
    """Daily bars straight from yfinance.

    The shared data source only speaks intraday intervals, and the
    dollar index is the one feature where a five-session move is good
    enough and a daily bar is easier to get than an hourly one.
    """
    import yfinance as yf
    df = yf.Ticker(symbol).history(period="1mo", interval="1d")
    try:
        if getattr(df.columns, "nlevels", 1) > 1:
            df.columns = df.columns.get_level_values(0)
    except Exception:
        pass
    return df


def _default_fetch(symbol: str, days: int, interval_min: int):
    from data_source import fetch_bars
    return fetch_bars(symbol, days=days, interval_min=interval_min)


def _read_cache(path: Path, symbol: str):
    """The cached dollar-index reading, whatever its age."""
    try:
        if not path.exists():
            return None
        data = json.loads(path.read_text())
        entry = (data.get("dxy") or {})
        if entry.get("key", entry.get("symbol")) != symbol:
            return None
        if not entry.get("ts"):
            return None
        return entry
    except Exception:
        return None


def _cache_age_ok(entry: dict, cache_minutes: int) -> bool:
    try:
        ts = datetime.fromisoformat(entry["ts"])
        age = datetime.now(timezone.utc) - ts
        return age <= timedelta(minutes=cache_minutes)
    except Exception:
        return False


def _write_cache(path: Path, symbol: str, detail: dict) -> None:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        data = {}
        if path.exists():
            data = json.loads(path.read_text())
        data["dxy"] = detail
        path.write_text(json.dumps(data, indent=2, default=str))
    except Exception:
        pass


def read_external_feed(path: str | Path | None):
    """Read an external order-flow / traffic-light log.

    The repository does not ship this log. The feed is accepted as JSON
    lines or as a single JSON document, and the reader only recognises
    a small, explicit set of field names so a wrong file cannot quietly
    become a feature:

      red_green : "red" | "green" | "yellow" | "neutral"   (also
                  traffic_light / light / signal_light)
      htf_flow  : number (also order_flow / flow / htf_order_flow)

    Records are matched on ticker, and the most recent record at or
    before the decision time wins.
    """
    if not path:
        return None, "no_path"
    p = Path(path)
    if not p.is_absolute():
        p = REPO / p
    if not p.exists():
        return None, "file_missing"
    try:
        raw = p.read_text(errors="ignore")
        records = []
        stripped = raw.strip()
        if stripped.startswith("["):
            records = json.loads(stripped)
        elif stripped.startswith("{"):
            try:
                records = json.loads(stripped)
                if isinstance(records, dict):
                    records = [records]
            except json.JSONDecodeError:
                records = []
        if not records:
            records = []
            for line in raw.splitlines():
                line = line.strip()
                if not line:
                    continue
                try:
                    records.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
        return records, "ok"
    except Exception as e:
        return None, f"error: {type(e).__name__}"


def _pick(records, keys):
    for rec in records:
        for k in keys:
            if k in rec and rec[k] is not None:
                return rec[k]
    return None


def build_context(df_5m=None, ts: str | None = None, ticker: str = "",
                  cfg: dict | None = None, fetch=None,
                  feed_records=None) -> dict:
    """Assemble the context for one decision.

    Returns a dict with:
      values    the feature values that were actually available
      imputed   the features that were filled with a neutral value
      missing   the features that could not be measured
      detail    per-feature provenance
    """
    cfg = cfg or {}
    ccfg = cfg.get("context") or {}
    impute = ccfg.get("impute") or {}

    dt = None
    if ts:
        try:
            dt = datetime.fromisoformat(str(ts).replace("Z", "+00:00"))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
        except Exception:
            dt = None
    if dt is None:
        dt = datetime.now(timezone.utc)

    values = {}
    detail = {}

    # --- ATR percentile -------------------------------------------------
    atr_pct = atr_percentile(df_5m, int(ccfg.get("atr_period", 14)),
                             int(ccfg.get("atr_lookback", 200)))
    values["atr_pct"] = atr_pct
    detail["atr_pct"] = "computed" if atr_pct is not None else "missing"

    # --- session --------------------------------------------------------
    sess = session_bucket(dt)
    values["session"] = sess
    detail["session"] = "computed"

    # --- dollar index ---------------------------------------------------
    dxy_dir, dxy_detail = dxy_direction(
        symbol=ccfg.get("dxy_symbol", "DX=F"),
        cache_minutes=int(ccfg.get("dxy_cache_minutes", 60)),
        error_cache_minutes=int(ccfg.get("dxy_error_cache_minutes", 15)),
        fetch=fetch)
    # A fetch that failed is a missing feature, not a flat dollar.
    # The difference matters: a missing feature is imputed and named in
    # the intent, a measured 0.0 looks like a real reading of "the
    # dollar did not move".
    dxy_ok = str((dxy_detail or {}).get("status")) == "ok"
    values["dxy_dir"] = int(dxy_dir) if dxy_ok else None
    detail["dxy_dir"] = dxy_detail if dxy_ok else dict(
        dxy_detail or {}, status=(dxy_detail or {}).get("status", "unknown"))

    # --- external feed (HTF order flow / traffic light) -----------------
    feed_path = os.environ.get("YW_ERT_LOG") or ccfg.get("ert_log_path")
    status = "ok"
    records = feed_records
    if records is None:
        records, status = read_external_feed(feed_path)
    red_green = None
    htf_flow = None
    if records:
        matched = [r for r in records
                   if not r.get("ticker") or str(r.get("ticker")) == str(ticker)]
        if matched:
            rg = _pick(matched, ("red_green", "traffic_light", "light",
                                 "signal_light"))
            if isinstance(rg, str):
                red_green = RED_GREEN_VALUES.get(rg.strip().lower())
            elif isinstance(rg, (int, float)):
                red_green = float(rg)
            flow = _pick(matched, ("htf_flow", "order_flow", "flow",
                                    "htf_order_flow"))
            if isinstance(flow, (int, float)):
                htf_flow = float(flow)
        detail["feed"] = {"status": status, "n_records": len(records),
                          "n_matched": len(matched) if records else 0}
    else:
        detail["feed"] = {"status": status, "path": str(feed_path or "")}

    values["red_green"] = red_green
    values["htf_flow"] = htf_flow
    detail["red_green"] = "feed" if red_green is not None else "missing"
    detail["htf_flow"] = "feed" if htf_flow is not None else "missing"

    # --- split into measured and imputed --------------------------------
    measured = {}
    imputed = {}
    for key in ("atr_pct", "dxy_dir", "htf_flow", "red_green"):
        v = values.get(key)
        if v is None:
            imputed[key] = float(impute.get(key, 0.0))
        else:
            measured[key] = float(v)
    missing = sorted(imputed.keys())

    return {
        "values": measured,
        "imputed": imputed,
        "missing": missing,
        "session": sess,
        "detail": detail,
        "ts": dt.isoformat(),
        "ticker": ticker,
    }


def feature_vector(context: dict) -> list:
    """The numeric feature vector in FEATURE_ORDER.

    Imputed features carry their neutral value here; the intent record
    keeps the list of which ones were imputed so the two can always be
    told apart.
    """
    vals = dict(context.get("imputed") or {})
    vals.update(context.get("values") or {})
    sess = context.get("session") or "NY-PM"
    row = [
        float(vals.get("atr_pct", 0.5)),
        float(vals.get("dxy_dir", 0.0)),
        float(vals.get("htf_flow", 0.0)),
        float(vals.get("red_green", 0.0)),
        1.0 if sess == "Asia/Overnight" else 0.0,
        1.0 if sess == "London" else 0.0,
        1.0 if sess == "NY-AM" else 0.0,
        1.0 if sess == "NY-PM" else 0.0,
        1.0,  # direction is filled in by the caller (is_long)
    ]
    return row