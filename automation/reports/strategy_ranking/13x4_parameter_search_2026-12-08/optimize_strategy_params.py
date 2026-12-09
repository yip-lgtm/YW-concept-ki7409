#!/usr/bin/env python3
"""Bounded signal-parameter search for the 60d 13x4 baseline.

The original $100/$150 bracket, 12-bar cooldown and 48-bar holding cap remain
fixed. Only parameters already exposed by applicable repository detectors are
searched. One parameter set is selected per strategy across its applicable
symbols. Selection uses three chronological 15-calendar-day training folds;
the final 15 days are reported once as holdout and never used for selection.
"""
from __future__ import annotations
import sys, json, itertools
from pathlib import Path
from datetime import timezone
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import backtest_13x4 as bt
sys.path.insert(0, str(bt.REPO / "automation" / "src"))
import yw_indicators as yi
import yw_indicators_extra as ye
import yw_indicators_argon as argon

OUT = bt.OUT
FOLD_DAYS = 15
HOLDOUT_DAYS = 15
MIN_TRAIN_TRADES = 30
MIN_FOLD_TRADES = 8
RSI_BASE_CACHE = {}

# Grid is intentionally bounded and declared before evaluation.
GRIDS = {
    "Two-Yang-One-Yin": [
        {"body_ratio": b, "allow_short": s}
        for b in (0.20, 0.30, 0.40, 0.50) for s in (False, True)
    ],
    "RSI-Divergence": [
        {"lookback": lb, "ema_filter": ema, "volume_filter": vol,
         "min_strength": strength}
        for lb in (20, 30) for ema, vol in ((True, True), (True, False),
                                           (False, True), (False, False))
        for strength in (30, 40)
    ],
    "50-20-Pullback": [{"lookback": lb} for lb in (15, 20, 30, 40, 50)],
    "CRT": [
        {"max_raid_depth_pct": depth, "mss_bars": mss,
         "use_last_raid": last, "min_crt_range_pct": minrange}
        for depth in (None, 0.10) for mss in (1, 2)
        for last in (False, True) for minrange in (None, 0.05)
    ],
    "Argon Gold SOP": [{"max_age_bars": n} for n in (3, 6, 9)],
}

FIXED_IMPLEMENTATIONS = ["H-Pattern", "3-Pushes", "Stair-Pattern", "Kell-Cycle"]
NON_TUNABLE_OR_UNAVAILABLE = {
    "TTFM": "N/A: no distinct executable TTFM rule set; TTrades is not substituted.",
    "YW Indicator": "N/A: no executable YW Indicator rule set; B1 is not substituted.",
    "OCS BTC 5m": "N/A: BTC-USD-specific implementation is not ported to these futures.",
    "TTrades Model": "No trades in baseline on MNQ/MGC/M2K; MBT daily history insufficient. Repository provides no exposed tuning parameters for this adaptation.",
    "H-Pattern": "Fixed: detector thresholds are hard-coded; no search parameter is exposed.",
    "3-Pushes": "Fixed: detector thresholds are hard-coded; no search parameter is exposed.",
    "Stair-Pattern": "Fixed: detector thresholds are hard-coded; no search parameter is exposed.",
    "Kell-Cycle": "Fixed: detector thresholds are hard-coded; no search parameter is exposed.",
}


def resample(df, rule):
    return bt.ohlcv_resample(df, rule)


def get_signal(strategy, df, idx, h4, h4_end_ns, cfg, h1all=None, h1end=None,
                ma_context=None):
    # Pass only the exact history consumed by each detector; several detectors
    # immediately tail this data, and copying the full prefix per bar is costly.
    if strategy == "Two-Yang-One-Yin":
        window = df.iloc[max(0, idx - 9):idx + 1]
    elif strategy == "RSI-Divergence":
        window = df.iloc[max(0, idx + 1 - max(50, cfg["lookback"])):idx + 1]
    elif strategy == "CRT":
        window = df.iloc[max(0, idx - 47):idx + 1]
    else:
        window = df.iloc[:idx + 1]
    last = window.iloc[-1]
    if strategy == "Two-Yang-One-Yin":
        r = yi.detect_two_yang_one_yin(window, body_ratio=cfg["body_ratio"],
                                       allow_short=cfg["allow_short"])
        if r.get("present"):
            return r.get("direction"), r.get("details", "")
    elif strategy == "RSI-Divergence":
        r = yi.detect_rsi_divergence(window, lookback=cfg["lookback"],
                                     ema_filter=cfg["ema_filter"],
                                     volume_filter=cfg["volume_filter"])
        if r.get("type") in ("bullish", "bearish") and r.get("strength", 0) >= cfg["min_strength"]:
            return ("long" if r["type"] == "bullish" else "short"), f"RSI {r}"
    elif strategy == "50-20-Pullback":
        ema20, sma50, golden, death = ma_context
        cross_type = "none"
        low = max(1, idx + 1 - cfg["lookback"])
        lo = low + 1
        gi, di = np.flatnonzero(golden[lo:idx + 1]), np.flatnonzero(death[lo:idx + 1])
        last_g = lo + int(gi[-1]) if len(gi) else -1
        last_d = lo + int(di[-1]) if len(di) else -1
        if last_g > last_d:
            cross_type = "golden"
        elif last_d >= lo:
            cross_type = "death"
        last = float(df["Close"].iloc[idx])
        last_ema = float(ema20.iloc[idx])
        dist = (last - last_ema) / last_ema * 100
        pullback = "at_ema20" if abs(dist) < 0.1 else ("below_ema20" if dist < -0.1 else ("above_ema20" if dist > 0.5 else "near_ema20"))
        if cross_type in ("golden", "death") and pullback in ("near_ema20", "at_ema20"):
            return ("long" if cross_type == "golden" else "short"), f"cross={cross_type}; pullback={pullback}"
    elif strategy == "CRT":
        n4 = int(np.searchsorted(h4_end_ns, (df.index[idx] + pd.Timedelta(minutes=5)).value, side="right"))
        r = ye.detect_crt(h4.iloc[:n4], window, **cfg)
        if r.get("present"):
            direction = {"bullish": "long", "bearish": "short"}.get(r.get("direction"))
            if direction:
                return direction, str(r)[:180]
    elif strategy == "Argon Gold SOP":
        # Only the applicable MGC cell is evaluated. Context mirrors the baseline runner.
        n1 = int(np.searchsorted(h1end, (df.index[idx] + pd.Timedelta(minutes=5)).value, side="right"))
        h1 = h1all.iloc[:n1].tail(12)
        m5ctx = df.iloc[max(0, idx - 240):idx + 1]
        m15ctx = argon._resample_15m(m5ctx)
        r = argon.detect_argon_gold(m5ctx, h1, m15ctx, max_age_bars=cfg["max_age_bars"])
        if r.get("present") and r.get("direction") in ("long", "short"):
            return r["direction"], str(r)[:180]
    return None, ""


def run_cell(strategy, ticker, df, mult, cfg, start, end):
    h4 = resample(df, "4h") if strategy == "CRT" else pd.DataFrame()
    h4_end = (h4.index + pd.Timedelta(hours=4)).asi8 if len(h4) else np.array([], dtype=np.int64)
    h1all = resample(df, "1h") if strategy == "Argon Gold SOP" else None
    h1end = (h1all.index + pd.Timedelta(hours=1)).asi8 if h1all is not None and len(h1all) else np.array([], dtype=np.int64)
    if strategy == "50-20-Pullback":
        ema20, sma50 = yi.compute_ma(df["Close"], 20, "ema"), yi.compute_ma(df["Close"], 50, "sma")
        ev, sv = ema20.to_numpy(), sma50.to_numpy()
        ma_context = (ema20, sma50, np.r_[False, (ev[:-1] <= sv[:-1]) & (ev[1:] > sv[1:])],
                      np.r_[False, (ev[:-1] >= sv[:-1]) & (ev[1:] < sv[1:])])
    else:
        ma_context = None
    last_trade_idx = -bt.COOLDOWN_BARS
    trades = []
    first_i = 60
    # Require all 48 bars to finish inside this segment to avoid boundary leakage.
    end_ns = end.value
    first_i = max(first_i, int(df.index.searchsorted(start - pd.Timedelta(minutes=5), side="left")))
    last_i = min(len(df) - bt.LOOKAHEAD_BARS,
                 int(df.index.searchsorted(end - pd.Timedelta(minutes=5), side="left")))
    for idx in range(first_i, last_i):
        ts = df.index[idx]
        signal_close = ts + pd.Timedelta(minutes=5)
        if signal_close < start or signal_close > end:
            continue
        if idx - last_trade_idx < bt.COOLDOWN_BARS:
            continue
        direction, details = get_signal(strategy, df, idx, h4, h4_end, cfg, h1all, h1end, ma_context)
        if direction not in ("long", "short"):
            continue
        entry_idx = idx + 1
        future = df.iloc[entry_idx:entry_idx + bt.LOOKAHEAD_BARS]
        if len(future) < bt.LOOKAHEAD_BARS:
            continue
        entry_time = future.index[0]
        if entry_time < start or (future.index[-1] + pd.Timedelta(minutes=5)) > end:
            continue
        result = bt.simulate(direction, float(future["Open"].iloc[0]), future,
                             bt.STOP_USD / mult, bt.TARGET_USD / mult, mult)
        exit_idx = min(result["bars_held"] - 1, len(future) - 1)
        trades.append({"strategy": strategy, "ticker": ticker,
                       "entry_time": entry_time, "exit_time": future.index[exit_idx],
                       "gross_pnl": result["gross_pnl_usd"],
                       "net_pnl_5": result["gross_pnl_usd"] - 5.0,
                       "exit_type": result["exit_type"], "details": details})
        last_trade_idx = idx
    return trades


def collect_events(strategy, ticker, df, cfg):
    """Run the detector once per bar/config, independent of evaluation fold."""
    h4 = resample(df, "4h") if strategy == "CRT" else pd.DataFrame()
    h4_end = (h4.index + pd.Timedelta(hours=4)).asi8 if len(h4) else np.array([], dtype=np.int64)
    h1all = resample(df, "1h") if strategy == "Argon Gold SOP" else None
    h1end = (h1all.index + pd.Timedelta(hours=1)).asi8 if h1all is not None and len(h1all) else np.array([], dtype=np.int64)
    if strategy == "50-20-Pullback":
        ema20 = yi.compute_ma(df["Close"], 20, "ema")
        sma50 = yi.compute_ma(df["Close"], 50, "sma")
        ev, sv = ema20.to_numpy(), sma50.to_numpy()
        ma_context = (ema20, sma50, np.r_[False, (ev[:-1] <= sv[:-1]) & (ev[1:] > sv[1:])],
                      np.r_[False, (ev[:-1] >= sv[:-1]) & (ev[1:] < sv[1:])])
    else:
        ma_context = None
    events = []
    first_i = max(60, int(df.index.searchsorted(bt.START_CUT - pd.Timedelta(minutes=5), side="left")))
    last_i = min(len(df) - bt.LOOKAHEAD_BARS,
                 int(df.index.searchsorted(bt.END_CUT - pd.Timedelta(minutes=5), side="left")))
    rsi_base = None
    if strategy == "RSI-Divergence":
        key = (ticker, int(cfg["lookback"]))
        if key not in RSI_BASE_CACHE:
            raw = {}
            for idx in range(first_i, last_i):
                if (idx - first_i) % 2500 == 0:
                    print(f"[rsi-base] {ticker} lookback={key[1]} bar {idx}/{last_i}", flush=True)
                history = df.iloc[max(0, idx + 1 - max(50, key[1])):idx + 1]
                raw[idx] = yi.detect_rsi_divergence(history, lookback=key[1],
                                                     ema_filter=False, volume_filter=False)
            RSI_BASE_CACHE[key] = raw
        rsi_base = RSI_BASE_CACHE[key]
    for idx in range(first_i, last_i):
        signal_close = df.index[idx] + pd.Timedelta(minutes=5)
        if signal_close < bt.START_CUT or signal_close >= bt.END_CUT:
            continue
        if (idx - first_i) % 2500 == 0:
            print(f"[scan] {strategy} {ticker} bar {idx}/{last_i}", flush=True)
        if strategy == "RSI-Divergence":
            r = rsi_base.get(idx, {"type": "none", "strength": 0})
            direction, details = None, ""
            if r.get("type") in ("bullish", "bearish"):
                strength = r.get("strength", 0)
                close = df["Close"].iloc[max(0, idx + 1 - cfg["lookback"]):idx + 1]
                if cfg["ema_filter"]:
                    ema50 = yi.compute_ma(close, 50, "ema").iloc[-1]
                    wrong_side = ((r["type"] == "bullish" and close.iloc[-1] < ema50) or
                                  (r["type"] == "bearish" and close.iloc[-1] > ema50))
                    if wrong_side:
                        strength = max(0, strength // 3)
                        direction = "long" if r["type"] == "bullish" else "short"
                if direction is None and cfg["volume_filter"]:
                    volume = df["Volume"].iloc[max(0, idx + 1 - cfg["lookback"]):idx + 1]
                    if volume.iloc[-1] < volume.tail(10).mean() * 1.2:
                        strength = max(0, strength // 2)
                if direction is None:
                    direction = "long" if r["type"] == "bullish" else "short"
                if strength >= cfg["min_strength"]:
                    details = f"RSI {r}"
                else:
                    direction = None
        else:
            direction, details = get_signal(strategy, df, idx, h4, h4_end, cfg, h1all, h1end, ma_context)
        if direction in ("long", "short"):
            events.append((idx, direction, details))
    return events


def replay_events(events, df, ticker, mult, start, end):
    """Reapply cooldown and the fixed execution model to one isolated segment."""
    trades = []
    last_trade_idx = -bt.COOLDOWN_BARS
    for idx, direction, details in events:
        signal_close = df.index[idx] + pd.Timedelta(minutes=5)
        if signal_close < start or signal_close >= end:
            continue
        if idx - last_trade_idx < bt.COOLDOWN_BARS:
            continue
        entry_idx = idx + 1
        future = df.iloc[entry_idx:entry_idx + bt.LOOKAHEAD_BARS]
        if len(future) < bt.LOOKAHEAD_BARS:
            continue
        entry_time = future.index[0]
        if entry_time < start or future.index[-1] + pd.Timedelta(minutes=5) > end:
            continue
        res = bt.simulate(direction, float(future["Open"].iloc[0]), future,
                          bt.STOP_USD / mult, bt.TARGET_USD / mult, mult)
        exit_idx = min(res["bars_held"] - 1, len(future) - 1)
        trades.append({"strategy": "", "ticker": ticker, "entry_time": entry_time,
                       "exit_time": future.index[exit_idx], "gross_pnl": res["gross_pnl_usd"],
                       "net_pnl_5": res["gross_pnl_usd"] - 5.0,
                       "exit_type": res["exit_type"], "details": details})
        last_trade_idx = idx
    return trades


def replay_universe(events_by_ticker, frames, applicable, start, end):
    out = []
    for ticker in applicable:
        out.extend(replay_events(events_by_ticker[ticker], frames[ticker], ticker,
                                 bt.SYMBOLS[ticker]["mult"], start, end))
    return out


def score(trades):
    if not trades:
        return {"n": 0, "net5": 0.0, "avg_net5": None, "pf": None, "maxdd": 0.0}
    p = np.array([t["net_pnl_5"] for t in trades], dtype=float)
    wins, losses = p[p > 0], p[p < 0]
    ordered = pd.DataFrame({"exit": pd.to_datetime([t["exit_time"] for t in trades], utc=True), "p": p})
    series = ordered.groupby("exit", sort=True).p.sum().to_numpy()
    eq = np.cumsum(series)
    peaks = np.maximum.accumulate(np.r_[0.0, eq])[1:]
    dd = eq - peaks
    return {"n": int(len(p)), "net5": float(p.sum()),
            "avg_net5": float(p.mean()),
            "pf": float(wins.sum() / abs(losses.sum())) if len(losses) else None,
            "maxdd": float(min(0.0, dd.min())) if len(dd) else 0.0}


def main():
    end = bt.END_CUT
    start = bt.START_CUT
    hold_start = end - pd.Timedelta(days=HOLDOUT_DAYS)
    train_start = start
    frames = {}
    for ticker, meta in bt.SYMBOLS.items():
        frames[ticker], _ = bt.read_5m(meta["cache"])
    output_rows = []
    selected = {}
    all_candidates = []
    for strategy, configs in GRIDS.items():
        applicable = list(bt.SYMBOLS)
        if strategy == "Argon Gold SOP":
            applicable = ["MGC=F"]
        folds = [(start + pd.Timedelta(days=15 * i), start + pd.Timedelta(days=15 * (i + 1))) for i in range(3)]
        evaluated = []
        print(f"[search] {strategy}: {len(configs)} candidates across {applicable}", flush=True)
        for candidate_i, cfg in enumerate(configs, 1):
            event_cache = {}
            for ticker in applicable:
                event_cache[ticker] = collect_events(strategy, ticker, frames[ticker], cfg)
            fold_scores = []
            fold_ns = []
            for fs, fe in folds:
                fold_trades = replay_universe(event_cache, frames, applicable, fs, fe)
                sc = score(fold_trades)
                fold_ns.append(sc["n"])
                if sc["n"] >= MIN_FOLD_TRADES and sc["avg_net5"] is not None:
                    fold_scores.append(sc["avg_net5"])
            train_trades = replay_universe(event_cache, frames, applicable, train_start, hold_start)
            sc = score(train_trades)
            valid = sc["n"] >= MIN_TRAIN_TRADES and len(fold_scores) == len(folds)
            rank = float(np.mean(fold_scores)) if valid else -1e12
            record = {"strategy": strategy, "params": cfg, "train": sc,
                      "fold_avg_net5": fold_scores, "fold_trade_counts": fold_ns,
                      "rank_score_mean_fold_avg_net5": rank, "eligible": valid}
            evaluated.append((record, event_cache))
            all_candidates.append(record)
            print(f"[search] {strategy} {candidate_i}/{len(configs)} eligible={valid} n={sc['n']} score={rank:.4f}", flush=True)
        eligible = [x for x in evaluated if x[0]["eligible"]]
        if eligible:
            winner, winner_events = max(eligible, key=lambda x: (x[0]["rank_score_mean_fold_avg_net5"], x[0]["train"]["net5"]))
            selected[strategy] = winner["params"]
            test_trades = replay_universe(winner_events, frames, applicable, hold_start, end)
            test_score = score(test_trades)
            baseline_cfg = {
                "Two-Yang-One-Yin": {"body_ratio": 0.3, "allow_short": False},
                "RSI-Divergence": {"lookback": 20, "ema_filter": True, "volume_filter": True, "min_strength": 30},
                "50-20-Pullback": {"lookback": 30},
                "CRT": {"max_raid_depth_pct": None, "mss_bars": 1, "use_last_raid": False, "min_crt_range_pct": None},
                "Argon Gold SOP": {"max_age_bars": 6},
            }[strategy]
            baseline_events = {ticker: collect_events(strategy, ticker, frames[ticker], baseline_cfg) for ticker in applicable}
            baseline_trades = replay_universe(baseline_events, frames, applicable, hold_start, end)
            base_score = score(baseline_trades)
            output_rows.append({"strategy": strategy, "status": "Optimized within declared grid",
                                "applicable_symbols": ", ".join(applicable),
                                "selected_params": json.dumps(winner["params"], ensure_ascii=False),
                                "train_n": winner["train"]["n"], "train_net_after_5": winner["train"]["net5"],
                                "train_avg_net_per_trade": winner["train"]["avg_net5"],
                                "train_pf_after_5": winner["train"]["pf"],
                                "fold_avg_net_scores": json.dumps(winner["fold_avg_net5"]),
                                "holdout_n": test_score["n"], "holdout_net_after_5": test_score["net5"],
                                "holdout_avg_net_per_trade": test_score["avg_net5"], "holdout_pf_after_5": test_score["pf"],
                                "baseline_holdout_n": base_score["n"], "baseline_holdout_net_after_5": base_score["net5"],
                                "baseline_holdout_pf_after_5": base_score["pf"],
                                "candidate_count": len(configs), "eligible_candidate_count": len(eligible)})
        else:
            output_rows.append({"strategy": strategy, "status": "No eligible parameter set: minimum sample/fold floor not met",
                                "applicable_symbols": ", ".join(applicable), "candidate_count": len(configs),
                                "eligible_candidate_count": 0})
    for strategy, reason in NON_TUNABLE_OR_UNAVAILABLE.items():
        output_rows.append({"strategy": strategy, "status": reason, "applicable_symbols": ""})
    result_df = pd.DataFrame(output_rows)
    result_df.to_csv(OUT / "parameter_optimization_summary.csv", index=False)
    pd.DataFrame([{**r, "params": json.dumps(r["params"], ensure_ascii=False),
                   "fold_avg_net5": json.dumps(r["fold_avg_net5"]),
                   "fold_trade_counts": json.dumps(r["fold_trade_counts"])} for r in all_candidates]).to_csv(
                       OUT / "parameter_search_trials.csv", index=False)
    manifest = {
        "created_utc": pd.Timestamp.now(tz="UTC").isoformat(),
        "data_snapshot": "Same cached 60d Yahoo 5m files as baseline report.",
        "strategy_level_shared_params": True,
        "fixed_execution": {"stop_usd": bt.STOP_USD, "target_usd": bt.TARGET_USD,
                            "cooldown_bars": bt.COOLDOWN_BARS, "max_holding_bars": bt.LOOKAHEAD_BARS,
                            "round_turn_cost_usd": 5.0},
        "split": {"training_calendar_days": 45, "holdout_calendar_days": 15,
                  "train_folds_calendar_days": [15, 15, 15], "holdout_used_for_selection": False},
        "selection_objective": "Maximize mean across three training folds of mean per-trade net USD P&L after assumed $5 round-turn cost; require at least 8 trades in each fold and 30 pooled training trades.",
        "candidate_grids": {k: v for k, v in GRIDS.items()},
        "limitations": ["Only detector parameters exposed by repository functions are searched; other implemented detectors remain at their repository defaults.",
                        "Strategies with N/A or insufficient data/no baseline trades are not assigned invented parameters.",
                        "The 15-day holdout is reported once; a positive holdout does not establish future profitability.",
                        "No initial capital was supplied; no percentage return is calculated."],
        "outputs": ["parameter_optimization_summary.csv", "parameter_search_trials.csv"]}
    (OUT / "parameter_optimization_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2, default=str) + "\n")
    write_report(result_df, manifest)
    print(result_df.to_string(index=False))


def write_report(df, manifest):
    lines = ["# 13 策略參數迭代：可調參數搜索結果", "",
             "## 搜索口徑", "",
             "每個策略使用跨適用商品共用的一組參數。搜尋固定保留 A 方案每口 $100 停損／$150 目標、12 根冷卻及最多 48 根持有窗。每筆往返成本以 $5 敏感度假設計入搜索分數，不代表經紀商報價。",
             "",
             "60 日樣本按時間切成前 45 日訓練及最後 15 日留出驗證；訓練期再切為三個連續 15 日區段。排序目標為三個訓練區段「每筆平均淨損益」的平均，且每段至少 8 筆、訓練合計至少 30 筆才納入勝出候選。留出期只作一次比較，沒有用來挑參數。",
             "",
             "這是有限候選格點內的最佳值，不是所有可能參數中的全域最佳，也不代表未來表現。搜尋僅調整倉庫 detector 已明確暴露的參數；其他有實作但未暴露參數的偵測器保持原始規則。N/A 策略及資料不足格不生成虛構參數。",
             "",
             "## 策略結果", "",
             "| 策略 | 狀態 | 搜索商品 | 勝出參數 | 訓練筆數 | 訓練淨損益 @$5 | 驗證筆數 | 驗證淨損益 @$5 | 基準驗證淨損益 @$5 | 候選數 |",
             "|---|---|---|---|---:|---:|---:|---:|---:|---:|"]
    for _, r in df.iterrows():
        if r.get("status") == "Optimized within declared grid":
            lines.append(f"| {r['strategy']} | 已搜索 | {r['applicable_symbols']} | `{r['selected_params']}` | {int(r['train_n'])} | {r['train_net_after_5']:.2f} | {int(r['holdout_n'])} | {r['holdout_net_after_5']:.2f} | {r['baseline_holdout_net_after_5']:.2f} | {int(r['candidate_count'])} |")
        else:
            lines.append(f"| {r['strategy']} | {r.get('status','')} | {r.get('applicable_symbols','')} | — | — | — | — | — | — | {r.get('candidate_count','—')} |")
    lines += ["", "完整候選試驗在 `parameter_search_trials.csv`；固定參數、切分時間及目標定義在 `parameter_optimization_manifest.json`。基準的完整交易紀錄、N/A 原因與資料限制見 `report.md`。", "",
              "本次不改動倉庫程式或 Git。策略偵測邏輯及其未暴露門檻不會因本次搜索而改寫；因此 H-Pattern、3-Pushes、Stair-Pattern、Kell-Cycle、TTrades Model 等未列入可調參數搜尋。TTFM、YW Indicator、OCS BTC 5m 維持 N/A；TTrades × MBT 仍受日線資料不足限制。", "",
              "## 可重現程式", "", "- `optimize_strategy_params.py`：依上述有限格點重跑訓練、驗證及候選排名。", "- `parameter_optimization_summary.csv`：策略級勝出配置與留出期比較。", "- `parameter_search_trials.csv`：完整參數候選紀錄。", "- `parameter_optimization_manifest.json`：切分與計分口徑。", ""]
    (OUT / "parameter_optimization_report.md").write_text("\n".join(lines), encoding="utf-8")

if __name__ == "__main__":
    main()
