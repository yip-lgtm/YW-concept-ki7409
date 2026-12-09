#!/usr/bin/env python3
"""Reproducible 13-strategy x 4-instrument, 60-calendar-day backtest.

Inputs are Yahoo Finance 5-minute caches in YAHOO_CACHE_DIR (default: home). The
repository detectors are called without changing their strategy conditions;
only the direction-code adapter and common execution model are applied.
Outputs are written beside this script unless BACKTEST_OUTPUT_DIR is set.
"""
from __future__ import annotations
import os, sys, json, math, hashlib, warnings, importlib.util
from pathlib import Path
from datetime import datetime, timezone, timedelta

import numpy as np
import pandas as pd
import yfinance as yf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore")

def find_repo_root(start: Path) -> Path:
    for candidate in (start, *start.parents):
        if (candidate / "automation" / "src").is_dir():
            return candidate
    raise RuntimeError("Cannot find repository root containing automation/src; set YW_REPO_ROOT.")

REPO = (Path(os.environ["YW_REPO_ROOT"]) if os.environ.get("YW_REPO_ROOT")
        else find_repo_root(Path(__file__).resolve().parent))
DATA_DIR = Path(os.environ.get("YAHOO_CACHE_DIR", Path.home()))
OUT = Path(os.environ.get("BACKTEST_OUTPUT_DIR", Path(__file__).resolve().parent))
OUT.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(REPO / "automation" / "src"))
sys.path.insert(0, str(REPO / "automation" / "scripts"))
from yw_backtest import detect_on_bar
import yw_indicators_argon as argon
import ttrades_btc as ttrades

TZ = "America/New_York"
SYMBOLS = {
    "MNQ=F": {"cache": DATA_DIR / "MNQ_F_60d_5m_yahoo.csv", "mult": 2.0},
    "MGC=F": {"cache": DATA_DIR / "MGC_F_60d_5m_yahoo.csv", "mult": 10.0},
    "MBT=F": {"cache": DATA_DIR / "MBT_F_60d_5m_yahoo.csv", "mult": 0.1},
    "M2K=F": {"cache": DATA_DIR / "M2K_F_60d_5m_yahoo.csv", "mult": 5.0},
}
STRATEGIES = [
    "H-Pattern", "3-Pushes", "Two-Yang-One-Yin", "RSI-Divergence",
    "50-20-Pullback", "Stair-Pattern", "TTFM", "CRT", "Kell-Cycle",
    "YW Indicator", "TTrades Model", "OCS BTC 5m", "Argon Gold SOP",
]
CORE = [
    "H-Pattern", "3-Pushes", "Two-Yang-One-Yin", "RSI-Divergence",
    "50-20-Pullback", "Stair-Pattern", "CRT", "Kell-Cycle",
]
LOOKAHEAD_BARS = 48
COOLDOWN_BARS = 12
STOP_USD = 100.0
TARGET_USD = 150.0
COST_SCENARIOS = [0.0, 2.0, 5.0]  # assumed round-turn cost per one contract, not a broker quote
RETRIEVED_AT = pd.Timestamp(os.environ.get("BACKTEST_END_UTC", "2026-12-08T12:17:05Z"))
if RETRIEVED_AT.tzinfo is None:
    raise ValueError("BACKTEST_END_UTC must include a timezone, preferably Z/UTC.")
RETRIEVED_AT = RETRIEVED_AT.tz_convert("UTC")
START_CUT = RETRIEVED_AT - pd.Timedelta(days=60)
END_CUT = RETRIEVED_AT


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def read_5m(path: Path) -> tuple[pd.DataFrame, dict]:
    raw = pd.read_csv(path)
    if "Datetime" not in raw.columns:
        raw = raw.rename(columns={raw.columns[0]: "Datetime"})
    idx = pd.to_datetime(raw.pop("Datetime"), utc=True, errors="coerce")
    raw.index = idx
    raw = raw[~raw.index.isna()].sort_index()
    raw = raw[~raw.index.duplicated(keep="last")]
    raw.index = raw.index.tz_convert(TZ)
    raw.columns = [str(c).title() for c in raw.columns]
    cols = ["Open", "High", "Low", "Close", "Volume"]
    missing = [c for c in cols if c not in raw.columns]
    if missing:
        raise ValueError(f"Missing columns in {path}: {missing}")
    df = raw[cols].apply(pd.to_numeric, errors="coerce")
    df = df.dropna(subset=["Open", "High", "Low", "Close"])
    # Yahoo labels each 5-minute bar by its open. Keep only bars fully closed
    # by the common retrieval/cutoff timestamp; no current partial bar is used.
    df = df[(df.index + pd.Timedelta(minutes=5) <= END_CUT)]
    info = {
        "path": str(path), "sha256": sha256(path), "raw_rows": int(len(raw)),
        "usable_rows": int(len(df)), "first_usable_et": str(df.index.min()) if len(df) else None,
        "last_usable_et": str(df.index.max()) if len(df) else None,
        "missing_ohlc_rows_removed": int(len(raw) - len(df)),
        "volume_missing_rows": int(df["Volume"].isna().sum()),
    }
    return df, info


def ohlcv_resample(df: pd.DataFrame, rule: str) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=["Open", "High", "Low", "Close", "Volume"])
    out = df.resample(rule, label="left", closed="left").agg({
        "Open": "first", "High": "max", "Low": "min", "Close": "last", "Volume": "sum"
    })
    return out.dropna(subset=["Open", "High", "Low", "Close"])


def download_daily(ticker: str) -> tuple[pd.DataFrame, dict]:
    """Fetch 2y D1 context because the repository's TTrades gate requires EMA50."""
    rec = {"ticker": ticker, "provider": "Yahoo Finance via yfinance", "period": "2y", "interval": "1d", "auto_adjust": True}
    try:
        x = yf.download(ticker, period="2y", interval="1d", progress=False,
                        auto_adjust=True, threads=False)
        if x is None or x.empty:
            rec["status"] = "unavailable"
            rec["rows"] = 0
            return pd.DataFrame(), rec
        if isinstance(x.columns, pd.MultiIndex):
            # Single-symbol yfinance responses may put OHLCV at either level.
            for level in (0, 1):
                vals = [str(v) for v in x.columns.get_level_values(level)]
                if all(c in vals for c in ("Open", "High", "Low", "Close")):
                    x.columns = x.columns.get_level_values(level)
                    break
        x.columns = [str(c).title() for c in x.columns]
        x = x[[c for c in ["Open", "High", "Low", "Close", "Volume"] if c in x.columns]].copy()
        if x.index.tz is None:
            x.index = x.index.tz_localize(TZ)
        else:
            x.index = x.index.tz_convert(TZ)
        x = x.sort_index()
        x = x[~x.index.duplicated(keep="last")]
        x = x.dropna(subset=["Open", "High", "Low", "Close"])
        # Daily Yahoo bars are labelled by session date. Exclude the cutoff
        # date itself so an incomplete current-session candle cannot leak.
        x = x.loc[x.index < END_CUT.tz_convert(TZ).normalize()]
        rec["daily_cutoff_rule"] = "exclude cutoff New York calendar date; use only prior dated daily bars"
        rec.update({"status": "ok", "rows": int(len(x)),
                    "first_et": str(x.index.min()) if len(x) else None,
                    "last_et": str(x.index.max()) if len(x) else None})
        return x, rec
    except Exception as e:
        rec.update({"status": "error", "rows": 0, "error": f"{type(e).__name__}: {e}"})
        return pd.DataFrame(), rec


def simulate(direction: str, entry: float, bars: pd.DataFrame, stop_points: float,
             target_points: float, multiplier: float) -> dict:
    sign = 1.0 if direction == "long" else -1.0
    sl = entry - sign * stop_points
    tp = entry + sign * target_points
    for j, (_, bar) in enumerate(bars.iterrows()):
        op, hi, lo = float(bar["Open"]), float(bar["High"]), float(bar["Low"])
        # Stops are stop-market in a gap; targets are conservative limit fills
        # at the target level. At the entry bar Open is the fill price itself.
        if direction == "long":
            if j > 0 and op <= sl:
                exit_price, exit_type = op, "stop_gap"
            elif j > 0 and op >= tp:
                exit_price, exit_type = tp, "target_gap"
            else:
                hit_sl, hit_tp = lo <= sl, hi >= tp
                if hit_sl and hit_tp:
                    exit_price, exit_type = sl, "stop_same_bar"
                elif hit_sl:
                    exit_price, exit_type = sl, "stop"
                elif hit_tp:
                    exit_price, exit_type = tp, "target"
                else:
                    continue
        else:
            if j > 0 and op >= sl:
                exit_price, exit_type = op, "stop_gap"
            elif j > 0 and op <= tp:
                exit_price, exit_type = tp, "target_gap"
            else:
                hit_sl, hit_tp = hi >= sl, lo <= tp
                if hit_sl and hit_tp:
                    exit_price, exit_type = sl, "stop_same_bar"
                elif hit_sl:
                    exit_price, exit_type = sl, "stop"
                elif hit_tp:
                    exit_price, exit_type = tp, "target"
                else:
                    continue
        pnl_points = sign * (exit_price - entry)
        return {"exit_price": exit_price, "exit_type": exit_type,
                "bars_held": j + 1, "pnl_points": pnl_points,
                "gross_pnl_usd": pnl_points * multiplier,
                "stop_price": sl, "target_price": tp}
    exit_price = float(bars["Close"].iloc[-1])
    pnl_points = sign * (exit_price - entry)
    pnl_points = max(-stop_points, min(target_points, pnl_points))
    return {"exit_price": entry + sign * pnl_points, "exit_type": "time_exit_48_bars",
            "bars_held": len(bars), "pnl_points": pnl_points,
            "gross_pnl_usd": pnl_points * multiplier,
            "stop_price": sl, "target_price": tp}


def append_trade(trades: list, strategy: str, ticker: str, direction: str,
                 signal_time: pd.Timestamp, entry_time: pd.Timestamp, entry: float,
                 details: str, future: pd.DataFrame, multiplier: float,
                 extra: dict | None = None) -> dict:
    result = simulate(direction, entry, future, STOP_USD / multiplier,
                      TARGET_USD / multiplier, multiplier)
    row = {
        "strategy": strategy, "ticker": ticker, "direction": direction,
        "signal_bar_close_et": signal_time.isoformat(), "entry_time_et": entry_time.isoformat(),
        "entry_price": entry, "stop_distance_points": STOP_USD / multiplier,
        "target_distance_points": TARGET_USD / multiplier,
        "stop_price": result["stop_price"], "target_price": result["target_price"],
        "exit_time_et": future.index[min(result["bars_held"] - 1, len(future) - 1)].isoformat(),
        "exit_price": result["exit_price"], "exit_type": result["exit_type"],
        "bars_held": result["bars_held"], "gross_pnl_points": result["pnl_points"],
        "gross_pnl_usd": result["gross_pnl_usd"],
        "R_multiple_vs_nominal_100": result["gross_pnl_usd"] / STOP_USD,
        "strategy_detail": str(details),
    }
    if extra:
        row.update(extra)
    trades.append(row)
    return row


def summarize_cell(strategy: str, ticker: str, status: str, reason: str,
                   trades: list[dict], multiplier: float) -> dict:
    if status == "N/A":
        return {"strategy": strategy, "ticker": ticker, "status": status,
                "reason": reason, "n_trades": None, "wins": None, "losses": None,
                "breakevens": None, "win_rate_pct": None, "profit_factor": None,
                "gross_pnl_usd": None, "avg_pnl_usd": None,
                "max_realized_drawdown_usd": None, "net_pnl_cost_0_usd": None,
                "net_pnl_cost_2_usd": None, "net_pnl_cost_5_usd": None,
                "avg_R": None, "avg_bars_held": None}
    p = np.array([float(t["gross_pnl_usd"]) for t in trades], dtype=float)
    n = int(len(p))
    wins = int((p > 0).sum())
    losses = int((p < 0).sum())
    breakevens = int((p == 0).sum())
    gp = float(p[p > 0].sum()) if n else 0.0
    gl = float(-p[p < 0].sum()) if n else 0.0
    pf = gp / gl if gl > 0 else None
    # Realized P&L is recognized at exit time, not signal/entry order. Aggregate
    # simultaneous exits before measuring peaks and drawdowns.
    if n:
        exits = pd.DataFrame({
            "exit_time": pd.to_datetime([t["exit_time_et"] for t in trades], utc=True),
            "pnl": p,
        }).groupby("exit_time", sort=True)["pnl"].sum().to_numpy()
        equity = np.cumsum(exits)
    else:
        equity = np.array([], dtype=float)
    peaks = np.maximum.accumulate(np.r_[0.0, equity]) if n else np.array([0.0])
    dd = equity - peaks[1:] if n else np.array([0.0])
    maxdd = float(min(0.0, dd.min())) if len(dd) else 0.0
    total = float(p.sum()) if n else 0.0
    return {
        "strategy": strategy, "ticker": ticker,
        "status": "Tested" if n else "No trades", "reason": reason,
        "n_trades": n, "wins": wins, "losses": losses, "breakevens": breakevens,
        "win_rate_pct": (wins / n * 100.0) if n else None,
        "profit_factor": pf, "gross_pnl_usd": total,
        "avg_pnl_usd": (total / n) if n else None,
        "max_realized_drawdown_usd": maxdd,
        "net_pnl_cost_0_usd": total,
        "net_pnl_cost_2_usd": total - n * 2.0,
        "net_pnl_cost_5_usd": total - n * 5.0,
        "avg_R": (float(p.mean()) / STOP_USD) if n else None,
        "avg_bars_held": (float(np.mean([t["bars_held"] for t in trades])) if n else None),
    }


def run_core(ticker: str, df: pd.DataFrame, mult: float) -> tuple[list[dict], list[dict]]:
    trades: list[dict] = []
    summary: list[dict] = []
    h4 = ohlcv_resample(df, "4h") if "CRT" in CORE else pd.DataFrame()
    h4_end_ns = (h4.index + pd.Timedelta(hours=4)).asi8 if len(h4) else np.array([], dtype=np.int64)
    close_ns = END_CUT.value
    for strategy in CORE:
        cell_trades: list[dict] = []
        last_trade_idx = -COOLDOWN_BARS
        first_i = 60
        print(f"  [{ticker}] {strategy}: scanning", flush=True)
        for idx in range(first_i, len(df) - LOOKAHEAD_BARS):
            ts = df.index[idx]
            bar_close = ts + pd.Timedelta(minutes=5)
            if bar_close < START_CUT or bar_close > END_CUT:
                continue
            if idx - last_trade_idx < COOLDOWN_BARS:
                continue
            if strategy == "CRT":
                n4 = int(np.searchsorted(h4_end_ns, bar_close.value, side="right"))
                h4_context = h4.iloc[:n4]
            else:
                h4_context = None
            sig = detect_on_bar(strategy, df, idx, h4_context)
            if not sig.get("signal"):
                continue
            direction = sig.get("direction")
            if strategy == "3-Pushes":
                direction = {"up": "long", "down": "short"}.get(direction)
            elif strategy == "CRT":
                direction = {"bullish": "long", "bearish": "short"}.get(direction)
            if direction not in ("long", "short"):
                continue
            entry_idx = idx + 1
            future = df.iloc[entry_idx:entry_idx + LOOKAHEAD_BARS]
            if len(future) < LOOKAHEAD_BARS:
                continue
            entry = float(future["Open"].iloc[0])
            entry_time = future.index[0]
            if entry_time < START_CUT or entry_time + pd.Timedelta(minutes=5) > END_CUT:
                continue
            t = append_trade(trades, strategy, ticker, direction, bar_close,
                             entry_time, entry, sig.get("details", ""), future, mult)
            cell_trades.append(t)
            last_trade_idx = idx
        summary.append(summarize_cell(strategy, ticker, "Tested", "Repository 5m detector; direction values mapped to long/short where needed.", cell_trades, mult))
    return trades, summary


def run_ttrades(ticker: str, df: pd.DataFrame, daily: pd.DataFrame,
                 mult: float) -> tuple[list[dict], dict]:
    cell_trades: list[dict] = []
    if daily.empty or len(daily) < 60:
        reason = "N/A: insufficient 2-year Yahoo daily context for the repository's D1 EMA50 gate."
        return cell_trades, summarize_cell("TTrades Model", ticker, "N/A", reason, [], mult)
    h1_all = ohlcv_resample(df, "1h")
    h4_all = ohlcv_resample(h1_all, "4h")
    m15_all = ohlcv_resample(df, "15min")
    h1_end = (h1_all.index + pd.Timedelta(hours=1)).asi8
    h4_end = (h4_all.index + pd.Timedelta(hours=4)).asi8
    m15_end = (m15_all.index + pd.Timedelta(minutes=15)).asi8
    daily_ns = daily.index.asi8
    last_trade_idx = -COOLDOWN_BARS
    used_h4_swing_ids: set[str] = set()
    print(f"  [{ticker}] TTrades Model: scanning", flush=True)
    for idx in range(60, len(df) - LOOKAHEAD_BARS):
        ts = df.index[idx]
        bar_close = ts + pd.Timedelta(minutes=5)
        if bar_close < START_CUT or bar_close > END_CUT:
            continue
        if idx - last_trade_idx < COOLDOWN_BARS:
            continue
        # The source runner has an OSOK Monday skip based on its HKT clock.
        if bar_close.tz_convert("Asia/Hong_Kong").weekday() == 0:
            continue
        n1 = int(np.searchsorted(h1_end, bar_close.value, side="right"))
        n4 = int(np.searchsorted(h4_end, bar_close.value, side="right"))
        n15 = int(np.searchsorted(m15_end, bar_close.value, side="right"))
        h1 = h1_all.iloc[:n1].tail(16)
        h4 = h4_all.iloc[:n4].tail(4)
        m15 = m15_all.iloc[:n15].tail(8)
        # daily Yahoo bars are date-labelled; exclude the current ET date so an
        # incomplete daily bar cannot enter the D1 trend filter.
        local_midnight = pd.Timestamp(bar_close.date()).tz_localize(TZ)
        nd = int(np.searchsorted(daily_ns, local_midnight.value, side="left"))
        d1 = daily.iloc[:nd]
        if len(h4) < 3 or len(m15) < 5 or len(h1) < 8 or len(d1) < 60:
            continue
        swing = ttrades.detect_c2_closure(h4)
        swing_type = "C2"
        if swing is None:
            swing = ttrades.detect_c3_closure(h4)
            swing_type = "C3"
        if swing is None:
            continue
        swing_id = f"{swing_type}:{h4.index[-1].isoformat()}"
        if swing_id in used_h4_swing_ids:
            continue
        direction = swing.get("direction")
        cisd = ttrades.check_cisd(m15, direction)
        eq_ok = ttrades.check_eq_respect(swing, m15)
        d1trend = ttrades.check_d1_trend(d1, direction)
        daily_profile = ttrades.check_daily_profile(h1)
        if not (cisd.get("confirmed") and eq_ok and d1trend.get("aligned")
                and not daily_profile.get("skip_ny", False)):
            continue
        atr_values = (h1["High"].tail(14) - h1["Low"].tail(14))
        atr = float(atr_values.mean()) if len(atr_values) else 0.0
        # Preserve the repository's structural-level validity gate. The chosen
        # common $100/$150 bracket replaces its native structural SL/1.6R exits.
        native_levels = ttrades.calculate_trade_levels(swing, atr) if atr > 0 else None
        if not native_levels:
            continue
        entry_idx = idx + 1
        future = df.iloc[entry_idx:entry_idx + LOOKAHEAD_BARS]
        if len(future) < LOOKAHEAD_BARS:
            continue
        entry_time = future.index[0]
        if entry_time < START_CUT or entry_time + pd.Timedelta(minutes=5) > END_CUT:
            continue
        entry = float(future["Open"].iloc[0])
        details = (f"{swing_type} {swing.get('side')} + M15 CISD + EQ + D1 {d1trend.get('trend')}; "
                   f"London-expanded gate={daily_profile.get('skip_ny')}")
        row = append_trade(cell_trades, "TTrades Model", ticker, direction,
                           bar_close, entry_time, entry, details, future, mult,
                           {"swing_type": swing_type, "swing_time_id": swing_id,
                            "native_entry_ref": native_levels.get("entry"),
                            "native_stop_ref": native_levels.get("sl")})
        last_trade_idx = idx
        used_h4_swing_ids.add(swing_id)
    reason = ("Repository TTrades-Fractal gates adapted to closed H4/M15/H1/D1 bars; "
              "one signal per H4 swing, Monday skip, common $100/$150 bracket.")
    return cell_trades, summarize_cell("TTrades Model", ticker, "Tested", reason, cell_trades, mult)


def run_argon_mgc(df: pd.DataFrame, mult: float) -> tuple[list[dict], dict]:
    ticker = "MGC=F"
    cell_trades: list[dict] = []
    h1_all = ohlcv_resample(df, "1h")
    h1_end = (h1_all.index + pd.Timedelta(hours=1)).asi8
    last_trade_idx = -COOLDOWN_BARS
    print("  [MGC=F] Argon Gold SOP: scanning", flush=True)
    for idx in range(60, len(df) - LOOKAHEAD_BARS):
        ts = df.index[idx]
        bar_close = ts + pd.Timedelta(minutes=5)
        if bar_close < START_CUT or bar_close > END_CUT:
            continue
        if idx - last_trade_idx < COOLDOWN_BARS:
            continue
        n1 = int(np.searchsorted(h1_end, bar_close.value, side="right"))
        h1 = h1_all.iloc[:n1].tail(12)
        if len(h1) < 12:
            continue
        # This detector uses the last 6 completed/near-completed M5 triggers,
        # previous completed 15m box bars, and closed 1h trend only.
        m5ctx = df.iloc[max(0, idx - 240):idx + 1]
        m15ctx = argon._resample_15m(m5ctx)
        signal = argon.detect_argon_gold(m5ctx, h1, m15ctx, max_age_bars=6)
        if not signal.get("present"):
            continue
        direction = signal.get("direction")
        if direction not in ("long", "short"):
            continue
        entry_idx = idx + 1
        future = df.iloc[entry_idx:entry_idx + LOOKAHEAD_BARS]
        if len(future) < LOOKAHEAD_BARS:
            continue
        entry_time = future.index[0]
        if entry_time < START_CUT or entry_time + pd.Timedelta(minutes=5) > END_CUT:
            continue
        entry = float(future["Open"].iloc[0])
        details = (f"{signal.get('model')} model; 1h bias={signal.get('bias_1h')}; "
                   f"native stop distance={signal.get('risk')} price points; "
                   f"original MGC cap=${argon.MGC_STOP_CAP:.2f}")
        append_trade(cell_trades, "Argon Gold SOP", ticker, direction, bar_close,
                     entry_time, entry, details, future, mult,
                     {"model": signal.get("model"), "trigger_bar": signal.get("trigger_bar"),
                      "bars_ago": signal.get("bars_ago"),
                      "native_stop_distance_points": signal.get("risk")})
        last_trade_idx = idx
    reason = ("Gold-only repository detector on MGC=F; preserves the original $5 price-distance signal cap, "
              "but common $100/$150 exits replace native structural levels.")
    return cell_trades, summarize_cell("Argon Gold SOP", ticker, "Tested", reason, cell_trades, mult)


def fmt_num(v, decimals=2):
    if v is None or pd.isna(v) or (isinstance(v, float) and not math.isfinite(v)):
        return "—"
    return f"{v:.{decimals}f}"


def write_outputs(all_summary: list[dict], all_trades: list[dict], data_manifest: dict,
                  daily_manifest: list[dict], git_info: dict):
    summary_df = pd.DataFrame(all_summary)
    strategy_order = {s: i for i, s in enumerate(STRATEGIES)}
    ticker_order = {s: i for i, s in enumerate(SYMBOLS)}
    summary_df["_s"] = summary_df["strategy"].map(strategy_order)
    summary_df["_t"] = summary_df["ticker"].map(ticker_order)
    summary_df = summary_df.sort_values(["_s", "_t"]).drop(columns=["_s", "_t"])
    trades_df = pd.DataFrame(all_trades)
    summary_df.to_csv(OUT / "summary_13x4.csv", index=False)
    trades_df.to_csv(OUT / "trade_log.csv", index=False)
    manifest = {
        "run_time_utc": datetime.now(timezone.utc).isoformat(),
        "repository": str(REPO), "git": git_info,
        "window_calendar_days": 60, "start_cut_utc": START_CUT.isoformat(),
        "end_cut_utc": END_CUT.isoformat(), "timezone_display": TZ,
        "signal_interval": "5m", "execution_fill": "next available 5m bar open after closed signal bar",
        "price_data": f"Yahoo Finance via yfinance; 5m period=60d, interval=5m, auto_adjust=True; common cutoff {END_CUT.isoformat()}",
        "warmup_data": daily_manifest,
        "input_5m_files": data_manifest,
        "symbols_usd_per_point": {k: v["mult"] for k, v in SYMBOLS.items()},
        "stop_target_usd_per_contract": {"stop": STOP_USD, "target": TARGET_USD},
        "stop_target_price_points": {k: {"stop": STOP_USD / v["mult"], "target": TARGET_USD / v["mult"]} for k, v in SYMBOLS.items()},
        "max_holding_bars": LOOKAHEAD_BARS, "cooldown_bars": COOLDOWN_BARS,
        "trade_overlap_note": "Cooldown is measured from signal bars, while holding can last 48 bars; trades within a strategy-symbol cell may overlap. Drawdown orders realized trade P&L by exit timestamp and is not a single-position equity curve.",
        "same_bar_stop_and_target": "stop first",
        "gap_handling": "stop-market gap fills at bar open; target fills conservatively at target level",
        "cost_scenarios_usd_per_round_turn": COST_SCENARIOS,
        "cost_note": "0/2/5 USD per single-contract round trip; 2/5 are illustrative sensitivity inputs, not broker quotes; summary contains gross and cost-adjusted arithmetic",
        "initial_capital": None,
        "warnings": [
            "No initial capital was supplied; no percentage return is reported.",
            "Yahoo continuous futures may not match tradable specific expiries or the actual roll and does not provide historical bid/ask or fees.",
        "Cooldown is 12 signal bars and maximum holding is 48 bars, so trades may overlap within a strategy-symbol cell; exit-time drawdown is not a single-position equity curve.",
            "Results are separate strategy-symbol tests, not a combined portfolio.",
            "This file records the baseline run only; parameter optimization and holdout comparison are in parameter_optimization_report.md.",
        ],
        "output_files": ["summary_13x4.csv", "trade_log.csv", "pnl_heatmap.png", "report.md"],
    }
    (OUT / "run_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2))
    make_heatmap(summary_df)
    write_report(summary_df, data_manifest, daily_manifest, git_info)


def make_heatmap(summary_df: pd.DataFrame):
    matrix = np.full((len(STRATEGIES), len(SYMBOLS)), np.nan)
    label_text = np.empty((len(STRATEGIES), len(SYMBOLS)), dtype=object)
    for i, s in enumerate(STRATEGIES):
        for j, t in enumerate(SYMBOLS):
            row = summary_df[(summary_df.strategy == s) & (summary_df.ticker == t)].iloc[0]
            if row["status"] == "N/A":
                label_text[i, j] = "N/A"
            else:
                val = float(row["gross_pnl_usd"] or 0)
                matrix[i, j] = val
                label_text[i, j] = f"${val:,.0f}\nN={int(row['n_trades'])}"
    finite = matrix[np.isfinite(matrix)]
    maxabs = float(np.max(np.abs(finite))) if len(finite) else 1.0
    maxabs = max(maxabs, 1.0)
    fig, ax = plt.subplots(figsize=(10, 8.5), constrained_layout=True)
    cmap = plt.get_cmap("RdYlGn").copy()
    cmap.set_bad("#c9cdd2")
    im = ax.imshow(np.ma.masked_invalid(matrix), cmap=cmap, vmin=-maxabs, vmax=maxabs, aspect="auto")
    ax.set_xticks(range(len(SYMBOLS)), list(SYMBOLS.keys()))
    ax.set_yticks(range(len(STRATEGIES)), STRATEGIES)
    ax.set_title("60-calendar-day gross P&L by strategy and futures symbol\n$100 nominal risk / $150 target per contract; N/A = unsupported")
    ax.set_xlabel("Yahoo Finance continuous futures ticker")
    ax.set_ylabel("Repository strategy")
    for i in range(len(STRATEGIES)):
        for j in range(len(SYMBOLS)):
            ax.text(j, i, label_text[i, j], ha="center", va="center", fontsize=8,
                    color="#222222" if np.isfinite(matrix[i, j]) else "#555555")
    fig.colorbar(im, ax=ax, label="Gross P&L (USD), per strategy-symbol cell")
    fig.savefig(OUT / "pnl_heatmap.png", dpi=180)
    plt.close(fig)


def write_report(df: pd.DataFrame, data_manifest: dict, daily_manifest: list[dict], git_info: dict):
    lines = [
        "# 13 策略 × MNQ、MGC、MBT、M2K：60 日回測",
        "",
        f"回測樣本為 **{START_CUT.tz_convert(TZ).strftime('%Y-%m-%d %H:%M %Z')} 至 {END_CUT.tz_convert(TZ).strftime('%Y-%m-%d %H:%M %Z')}**，共 60 個日曆日。訊號週期沿用倉庫設定的 5 分鐘。資料截點為 {END_CUT.strftime('%Y-%m-%d %H:%M:%S UTC')}。策略×商品共 52 格；按 A 方案，沒有明確可執行規則或不適用的組合列為 N/A。",
        "",
        "## 回測結果",
        "",
        "以下損益均為單筆 1 口、每口名目毛風險 $100／目標 $150 的結果。$2 與 $5 欄是每筆往返交易成本的敏感度假設，不是任何經紀商報價。最大回撤是單一策略×商品測試的已實現損益序列美元回撤，不是百分比，也不是組合回撤。",
        "",
        "| 策略 | 商品 | 狀態 | 交易數 | 勝率 | PF | 毛損益 USD | 最大回撤 USD | 淨損益 @$2 | 淨損益 @$5 |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for _, r in df.iterrows():
        if r["status"] == "N/A":
            cells = ["N/A", "N/A", "N/A", "N/A", "N/A", "N/A"]
        else:
            cells = [str(int(r["n_trades"])), fmt_num(r["win_rate_pct"], 1) + ("%" if pd.notna(r["win_rate_pct"]) else ""),
                     fmt_num(r["profit_factor"]), fmt_num(r["gross_pnl_usd"], 2),
                     fmt_num(r["max_realized_drawdown_usd"], 2),
                     fmt_num(r["net_pnl_cost_2_usd"], 2) + " / " + fmt_num(r["net_pnl_cost_5_usd"], 2)]
        if r["status"] == "N/A":
            lines.append(f"| {r['strategy']} | {r['ticker']} | N/A | — | — | — | — | — | — | — |")
        else:
            lines.append(f"| {r['strategy']} | {r['ticker']} | {r['status']} | {cells[0]} | {cells[1]} | {cells[2]} | {cells[3]} | {cells[4]} | {fmt_num(r['net_pnl_cost_2_usd'],2)} | {fmt_num(r['net_pnl_cost_5_usd'],2)} |")
    lines += [
        "",
        "![各策略與商品的毛損益熱圖](pnl_heatmap.png)",
        "",
        "## 執行規則與成本",
        "",
        f"每格獨立測試，不合併不同商品或策略。每次訊號須由已收線的 5 分鐘 K 確認，於下一根可用 5 分鐘 K 的開盤價進場；每格採 12 根訊號冷卻，最多持有 48 根 5 分鐘 K。冷卻期短於最長持有窗，因此同一策略×商品格可能同時有多筆未平倉交易；這不是單一持倉資金曲線。最大已實現回撤按平倉時間排序，同一時間平倉的損益先合併後計算，不代表可直接投入的資金曲線。停損／停利同根觸及時先計停損；持倉期間若開盤跳空越過停損，按該根開盤價退出。沒有在 48 根內觸及者按最後一根收盤退出，損益限制在名目停損／目標範圍內。",
        "",
        "每口美元／點乘數為 MNQ $2、MGC $10、M2K $5，取自倉庫合約設定；MBT 按 CME 0.10 BTC 合約單位換算為每個 BTC 指數點約 $0.10／口。因此本次停損／目標價格距離分別是 MNQ 50／75 點、MGC 10／15 點、MBT 1,000／1,500 點、M2K 20／30 點。[7] [8] [9]",
        "",
        "毛損益不扣佣金、交易所費用、點差或一般滑價。淨損益敏感度欄分別扣除每筆往返 $2 或 $5；它們只是假設，不代表實際成本。若開盤跳空穿越停損，單筆虧損可能大於名目 $100。沒有提供初始資金，所以不計報酬率百分比。",
        "",
        "## 策略覆蓋與資料限制",
        "",
        "八個倉庫通用 5 分鐘偵測器（H-Pattern、3-Pushes、Two-Yang-One-Yin、RSI-Divergence、50-20-Pullback、Stair-Pattern、CRT、Kell-Cycle）按 `yw_backtest.py` 呼叫規則測試。3-Pushes 的 `up/down` 映射為 `long/short`；CRT 的 `bullish/bearish` 映射為 `long/short`。CRT 只使用已完成的 4 小時 K，避免尚未收線的高週期資料造成前視偏誤。[1] [2] [3] [4]",
        "",
        "TTrades Model 由倉庫 `ttrades_btc.py` 的 H4 C2/C3、M15 CISD、EQ、D1 EMA50、日內 profile 過濾重建；使用 2 年日線資料作 EMA50 暖機，排除當日未完成 D1，並每個 H4 swing 僅保留首次可交易訊號。它的結構停損有效性仍作為訊號門檻，但出場改用本次共同 $100／$150 規則。這是對程式規則的回測適配，不代表 TTFM。[5]",
        "",
        "TTrades Model × MBT=F 列為 N/A：本次 2 年 Yahoo `MBT=F` 日線查詢只回傳 1 根（2026-12-08），不足以滿足程式 D1 EMA50 gate 至少 60 根日線的資料要求；因此未生成訊號或交易，並非策略無交易。",
        "",
        "Argon Gold SOP 只在 MGC=F 測試；其他三個商品 N/A。測試保留程式的 1 小時趨勢、15 分鐘箱體、5 分鐘確認及原始 $5 價格停損上限訊號門檻，出場採本次共同美元停損／目標，並不等同原始 SOP 的逐筆結構止損。[6]",
        "",
        "TTFM 四個商品均 N/A：雖有文件化概念，但沒有與 TTrades Model 程式不同、可直接執行的專屬回測規則；不把 TTrades 程式代替 TTFM。YW Indicator 四個商品均 N/A：倉庫的 B1 是另一策略，不能代替。OCS BTC 5m 四個商品均 N/A：程式限定 BTC-USD，這次指定的是 CME 期貨，故不把現貨邏輯移植到未列明合約。[1] [5] [10]",
        "",
        "5 分鐘 OHLCV 取自 Yahoo Finance 連續期貨資料，`period=60d`、`interval=5m`、`auto_adjust=True`；各商品的快取檔、SHA-256、行數與起訖時間列於 `run_manifest.json`。以共同時點裁切 60 個日曆日，較早的快取列只用作技術指標暖機。單一供應商的連續期貨歷史價不等同特定到期月可成交價格；此測試沒有重建換月交易、歷史 bid/ask、保證金或實際成本。[11] [12] [13] [14]",
        "",
        f"策略程式版本：Git `{git_info.get('head','unknown')}`（執行前工作樹狀態 `{git_info.get('status','unknown')}`）。回測結果是歷史假設模擬，不是實盤績效或交易指令；未做參數最佳化、樣本外切分或跨商品資金組合。",
        "",
        "## 可重現檔案",
        "",
        "- `summary_13x4.csv`：52 格彙總，包括 N/A 原因與成本敏感度。",
        "- `trade_log.csv`：逐筆訊號、入場、出場與毛損益。",
        "- `run_manifest.json`：資料版本、時間邊界、合約乘數、執行及成本假設。",
        "- `backtest_13x4.py`：本次回測執行程式。",
        "",
        "## References",
        "",
        "[1]: https://github.com/yip-lgtm/YW-concept-ki7409/blob/d9ee359/docs/STRATEGY-CATALOG.md \"Repository strategy catalog at the tested revision\"",
        "[2]: https://github.com/yip-lgtm/YW-concept-ki7409/blob/d9ee359/automation/src/yw_backtest.py \"Repository 5-minute backtest router and fill simulation\"",
        "[3]: https://github.com/yip-lgtm/YW-concept-ki7409/blob/d9ee359/automation/src/yw_indicators.py \"Repository base strategy detectors\"",
        "[4]: https://github.com/yip-lgtm/YW-concept-ki7409/blob/d9ee359/automation/src/yw_indicators_extra.py \"Repository CRT, Stair, and Kell detectors\"",
        "[5]: https://github.com/yip-lgtm/YW-concept-ki7409/blob/d9ee359/automation/scripts/ttrades_btc.py \"Repository TTrades Fractal model\"",
        "[6]: https://github.com/yip-lgtm/YW-concept-ki7409/blob/d9ee359/automation/src/yw_indicators_argon.py \"Repository Argon Gold SOP detector\"",
        "[7]: https://github.com/yip-lgtm/YW-concept-ki7409/blob/d9ee359/automation/config/contract_specs.json \"Repository micro futures price multipliers\"",
        "[8]: https://www.cmegroup.com/markets/cryptocurrencies/bitcoin/micro-bitcoin \"CME Micro Bitcoin futures contract specifications\"",
        "[9]: https://www.cmegroup.com/education/lessons/micro-bitcoin-futures-product-overview \"CME Micro Bitcoin futures product overview\"",
        "[10]: https://github.com/yip-lgtm/YW-concept-ki7409/blob/d9ee359/automation/src/ocs_btc_5m.py \"Repository OCS BTC 5-minute implementation\"",
        "[11]: https://finance.yahoo.com/quote/MNQ%3DF/history/ \"Yahoo Finance MNQ futures history\"",
        "[12]: https://finance.yahoo.com/quote/MGC%3DF/history/ \"Yahoo Finance MGC futures history\"",
        "[13]: https://finance.yahoo.com/quote/MBT%3DF/history/ \"Yahoo Finance MBT futures history\"",
        "[14]: https://finance.yahoo.com/quote/M2K%3DF/history/ \"Yahoo Finance M2K futures history\"",
    ]
    (OUT / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    # Verify source control state and immutable revision used for detector code.
    import subprocess
    try:
        head = subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "HEAD"], text=True).strip()
        status = subprocess.check_output(["git", "-C", str(REPO), "status", "--porcelain"], text=True).strip() or "clean"
    except Exception as e:
        head, status = "unknown", f"error: {e}"
    git_info = {"head": head, "status": status}
    print(f"Repository {head[:12]} status={status}", flush=True)

    frames, data_manifest = {}, {}
    for ticker, meta in SYMBOLS.items():
        df, info = read_5m(meta["cache"])
        frames[ticker] = df
        data_manifest[ticker] = info
        print(f"Loaded {ticker}: {len(df)} bars, {info['first_usable_et']} to {info['last_usable_et']}", flush=True)

    daily_frames, daily_manifest = {}, []
    for ticker in SYMBOLS:
        d1, info = download_daily(ticker)
        daily_frames[ticker] = d1
        daily_manifest.append(info)
        print(f"Daily warmup {ticker}: {info.get('status')} {info.get('rows')} rows", flush=True)

    all_trades: list[dict] = []
    all_summary: list[dict] = []
    for ticker, meta in SYMBOLS.items():
        df = frames[ticker]
        mult = meta["mult"]
        if len(df) < 200:
            for strategy in CORE:
                all_summary.append(summarize_cell(strategy, ticker, "N/A", "Insufficient 5m data.", [], mult))
            all_summary.append(summarize_cell("TTrades Model", ticker, "N/A", "Insufficient 5m data.", [], mult))
            continue
        trades, summary = run_core(ticker, df, mult)
        all_trades.extend(trades)
        all_summary.extend(summary)
        tt, ts = run_ttrades(ticker, df, daily_frames[ticker], mult)
        all_trades.extend(tt)
        all_summary.append(ts)

    # All 13 strategies x 4 instruments; strict applicability N/A cells.
    reasons = {
        "TTFM": "N/A: no dedicated executable TTFM backtest implementation distinct from the repository's TTrades Model; do not substitute TTrades.",
        "YW Indicator": "N/A: no executable YW Indicator rule set; repository B1 is a different strategy and is not substituted.",
        "OCS BTC 5m": "N/A: implementation and scanner are BTC-USD-specific; the requested instruments are CME futures and the repo has no OCS futures adaptation.",
    }
    for ticker in SYMBOLS:
        all_summary.append(summarize_cell("TTFM", ticker, "N/A", reasons["TTFM"], [], SYMBOLS[ticker]["mult"]))
        all_summary.append(summarize_cell("YW Indicator", ticker, "N/A", reasons["YW Indicator"], [], SYMBOLS[ticker]["mult"]))
        all_summary.append(summarize_cell("OCS BTC 5m", ticker, "N/A", reasons["OCS BTC 5m"], [], SYMBOLS[ticker]["mult"]))
        if ticker != "MGC=F":
            all_summary.append(summarize_cell("Argon Gold SOP", ticker, "N/A", "N/A: Gold-only SOP and detector; this is not a gold instrument.", [], SYMBOLS[ticker]["mult"]))
    argon_trades, argon_summary = run_argon_mgc(frames["MGC=F"], SYMBOLS["MGC=F"]["mult"])
    all_trades.extend(argon_trades)
    all_summary.append(argon_summary)

    # Ensure exactly one summary row per requested strategy x instrument.
    if len(all_summary) != len(STRATEGIES) * len(SYMBOLS):
        raise RuntimeError(f"Expected 52 summary cells; got {len(all_summary)}")
    pairs = [(r["strategy"], r["ticker"]) for r in all_summary]
    if len(set(pairs)) != 52:
        raise RuntimeError("Duplicate or missing strategy-instrument cells")
    write_outputs(all_summary, all_trades, data_manifest, daily_manifest, git_info)
    print(f"Wrote results to {OUT}; {len(all_trades)} trades, {len(all_summary)} cells", flush=True)

if __name__ == "__main__":
    main()
