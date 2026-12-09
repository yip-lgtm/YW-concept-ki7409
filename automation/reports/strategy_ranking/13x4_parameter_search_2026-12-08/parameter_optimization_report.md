# 13 策略參數迭代：可調參數搜索結果

## 搜索口徑

每個策略使用跨適用商品共用的一組參數。搜尋固定保留 A 方案每口 $100 停損／$150 目標、12 根冷卻及最多 48 根持有窗。每筆往返成本以 $5 敏感度假設計入搜索分數，不代表經紀商報價。

60 日樣本按時間切成前 45 日訓練及最後 15 日留出驗證；訓練期再切為三個連續 15 日區段。排序目標為三個訓練區段「每筆平均淨損益」的平均，且每段至少 8 筆、訓練合計至少 30 筆才納入勝出候選。留出期只作一次比較，沒有用來挑參數。

這是有限候選格點內的最佳值，不是所有可能參數中的全域最佳，也不代表未來表現。搜尋僅調整倉庫 detector 已明確暴露的參數；其他有實作但未暴露參數的偵測器保持原始規則。N/A 策略及資料不足格不生成虛構參數。

## 策略結果

| 策略 | 狀態 | 搜索商品 | 勝出參數 | 訓練筆數 | 訓練淨損益 @$5 | 驗證筆數 | 驗證淨損益 @$5 | 基準驗證淨損益 @$5 | 候選數 |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| Two-Yang-One-Yin | 已搜索 | MNQ=F, MGC=F, MBT=F, M2K=F | `{"body_ratio": 0.2, "allow_short": true}` | 1340 | -4148.00 | 407 | 2463.00 | 200.50 | 8 |
| RSI-Divergence | 已搜索 | MNQ=F, MGC=F, MBT=F, M2K=F | `{"lookback": 20, "ema_filter": true, "volume_filter": true, "min_strength": 40}` | 1106 | -5843.48 | 318 | -1722.49 | -4546.51 | 16 |
| 50-20-Pullback | 已搜索 | MNQ=F, MGC=F, MBT=F, M2K=F | `{"lookback": 50}` | 2020 | -11039.52 | 507 | 788.99 | -567.50 | 5 |
| CRT | 已搜索 | MNQ=F, MGC=F, MBT=F, M2K=F | `{"max_raid_depth_pct": 0.1, "mss_bars": 1, "use_last_raid": false, "min_crt_range_pct": null}` | 2234 | 6188.49 | 420 | -288.50 | 3550.49 | 16 |
| Argon Gold SOP | No eligible parameter set: minimum sample/fold floor not met | MGC=F | — | — | — | — | — | — | 3.0 |
| TTFM | N/A: no distinct executable TTFM rule set; TTrades is not substituted. |  | — | — | — | — | — | — | nan |
| YW Indicator | N/A: no executable YW Indicator rule set; B1 is not substituted. |  | — | — | — | — | — | — | nan |
| OCS BTC 5m | N/A: BTC-USD-specific implementation is not ported to these futures. |  | — | — | — | — | — | — | nan |
| TTrades Model | No trades in baseline on MNQ/MGC/M2K; MBT daily history insufficient. Repository provides no exposed tuning parameters for this adaptation. |  | — | — | — | — | — | — | nan |
| H-Pattern | Fixed: detector thresholds are hard-coded; no search parameter is exposed. |  | — | — | — | — | — | — | nan |
| 3-Pushes | Fixed: detector thresholds are hard-coded; no search parameter is exposed. |  | — | — | — | — | — | — | nan |
| Stair-Pattern | Fixed: detector thresholds are hard-coded; no search parameter is exposed. |  | — | — | — | — | — | — | nan |
| Kell-Cycle | Fixed: detector thresholds are hard-coded; no search parameter is exposed. |  | — | — | — | — | — | — | nan |

完整候選試驗在 `parameter_search_trials.csv`；固定參數、切分時間及目標定義在 `parameter_optimization_manifest.json`。基準的完整交易紀錄、N/A 原因與資料限制見 `report.md`。

本次不改動倉庫程式或 Git。策略偵測邏輯及其未暴露門檻不會因本次搜索而改寫；因此 H-Pattern、3-Pushes、Stair-Pattern、Kell-Cycle、TTrades Model 等未列入可調參數搜尋。TTFM、YW Indicator、OCS BTC 5m 維持 N/A；TTrades × MBT 仍受日線資料不足限制。

## 可重現程式

- `optimize_strategy_params.py`：依上述有限格點重跑訓練、驗證及候選排名。
- `parameter_optimization_summary.csv`：策略級勝出配置與留出期比較。
- `parameter_search_trials.csv`：完整參數候選紀錄。
- `parameter_optimization_manifest.json`：切分與計分口徑。
