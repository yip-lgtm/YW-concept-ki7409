#!/usr/bin/env python3
"""Fetch and validate the shared 60-day, 5-minute futures snapshot for CI."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = next((p for p in HERE.parents if (p / "automation" / "src").is_dir()), None)
if REPO is None:
    raise RuntimeError("Cannot locate repository root containing automation/src.")
sys.path.insert(0, str(REPO / "automation" / "src"))
from data_source import fetch_bars  # noqa: E402

SYMBOLS = {
    "MNQ=F": "MNQ_F_60d_5m_yahoo.csv",
    "MGC=F": "MGC_F_60d_5m_yahoo.csv",
    "MBT=F": "MBT_F_60d_5m_yahoo.csv",
    "M2K=F": "M2K_F_60d_5m_yahoo.csv",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def parse_utc(value: str) -> pd.Timestamp:
    ts = pd.Timestamp(value)
    if ts.tzinfo is None:
        raise ValueError("--end-utc must include a timezone, for example 2026-12-09T10:00:00Z")
    return ts.tz_convert("UTC")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--end-utc", required=True, help="Common completed-bar cutoff in ISO-8601 UTC")
    parser.add_argument("--output-dir", default=os.environ.get("YAHOO_CACHE_DIR", str(Path.home())))
    parser.add_argument("--min-bars", type=int, default=2000)
    args = parser.parse_args()

    end = parse_utc(args.end_utc)
    start = end - pd.Timedelta(days=60)
    now = pd.Timestamp.now(tz="UTC")
    if end > now + pd.Timedelta(minutes=5):
        raise ValueError(f"Cutoff {end.isoformat()} is in the future.")
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest = {
        "provider": "Yahoo Finance via repository automation/src/data_source.py",
        "interval": "5m",
        "requested_start_utc": start.isoformat(),
        "common_end_cutoff_utc": end.isoformat(),
        "window_calendar_days": 60,
        "auto_adjust": True,
        "symbols": {},
    }

    for ticker, filename in SYMBOLS.items():
        print(f"[data] fetching {ticker} (60d, 5m)", flush=True)
        df = fetch_bars(ticker, days=60, interval_min=5, use_polygon=False, use_cache=False)
        if df is None or df.empty:
            raise RuntimeError(f"Yahoo returned no 5-minute data for {ticker}; stopping instead of writing partial results.")
        if isinstance(df.columns, pd.MultiIndex):
            raise RuntimeError(f"Unexpected MultiIndex OHLCV columns for {ticker}: {df.columns.tolist()}")
        df = df.copy()
        df.columns = [str(c).title() for c in df.columns]
        required = ["Open", "High", "Low", "Close", "Volume"]
        missing = [col for col in required if col not in df.columns]
        if missing:
            raise RuntimeError(f"{ticker} missing OHLCV columns: {missing}")
        idx = pd.DatetimeIndex(pd.to_datetime(df.index, errors="coerce"))
        if idx.tz is None:
            idx = idx.tz_localize("UTC")
        else:
            idx = idx.tz_convert("UTC")
        df.index = idx
        df = df[~df.index.isna()].sort_index()
        df = df[~df.index.duplicated(keep="last")]
        # Keep the exact common snapshot window, including for historical cutoffs.
        df = df.loc[(df.index >= start) & (df.index <= end)]
        df = df[required].apply(pd.to_numeric, errors="coerce")
        df = df.dropna(subset=["Open", "High", "Low", "Close"])
        if len(df) < args.min_bars:
            raise RuntimeError(f"{ticker} returned only {len(df)} usable bars (minimum {args.min_bars}).")
        first, last = df.index.min(), df.index.max()
        if first > start + pd.Timedelta(days=1):
            raise RuntimeError(f"{ticker} history starts at {first}; it does not cover the requested 60-day window from {start}.")
        if last < end - pd.Timedelta(days=7):
            raise RuntimeError(f"{ticker} latest bar {last} is over 7 days before requested cutoff {end}.")

        path = out_dir / filename
        df.index.name = "Datetime"
        df.to_csv(path, index=True)
        manifest["symbols"][ticker] = {
            "file": filename,
            "sha256": sha256(path),
            "usable_rows": int(len(df)),
            "first_bar_utc": first.isoformat(),
            "last_bar_utc": last.isoformat(),
            "cache_path": str(path),
        }
        print(f"[data] {ticker}: {len(df)} bars, {first.isoformat()} → {last.isoformat()}", flush=True)

    manifest_path = out_dir / "market_data_manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[data] validated common snapshot through {end.isoformat()}; manifest={manifest_path}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
