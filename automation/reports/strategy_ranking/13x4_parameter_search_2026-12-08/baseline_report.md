# 13 策略 × MNQ、MGC、MBT、M2K：60 日回測

回測樣本為 **2026-10-09 08:17 EDT 至 2026-12-08 07:17 EST**，共 60 個日曆日。訊號週期沿用倉庫設定的 5 分鐘。資料截點以 2026-12-08 12:17:05 UTC 的共同快照為準。策略×商品共 52 格；按 A 方案，沒有明確可執行規則或不適用的組合列為 N/A。

## 回測結果

以下損益均為單筆 1 口、每口名目毛風險 $100／目標 $150 的結果。$2 與 $5 欄是每筆往返交易成本的敏感度假設，不是任何經紀商報價。最大回撤是單一策略×商品測試的已實現損益序列美元回撤，不是百分比，也不是組合回撤。

| 策略 | 商品 | 狀態 | 交易數 | 勝率 | PF | 毛損益 USD | 最大回撤 USD | 淨損益 @$2 | 淨損益 @$5 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| H-Pattern | MNQ=F | Tested | 55 | 32.7% | 0.63 | -1575.00 | -2525.00 | -1685.00 | -1850.00 |
| H-Pattern | MGC=F | Tested | 60 | 45.0% | 1.26 | 755.00 | -1266.00 | 635.00 | 455.00 |
| H-Pattern | MBT=F | Tested | 88 | 51.1% | 1.23 | 535.00 | -649.00 | 359.00 | 95.00 |
| H-Pattern | M2K=F | Tested | 49 | 46.9% | 0.99 | -6.00 | -450.50 | -104.00 | -251.00 |
| 3-Pushes | MNQ=F | Tested | 360 | 43.3% | 1.12 | 2396.50 | -1650.00 | 1676.50 | 596.50 |
| 3-Pushes | MGC=F | Tested | 332 | 39.2% | 0.83 | -3351.01 | -3965.00 | -4015.01 | -5011.01 |
| 3-Pushes | MBT=F | Tested | 460 | 50.0% | 1.07 | 826.00 | -1800.00 | -94.00 | -1474.00 |
| 3-Pushes | M2K=F | Tested | 343 | 46.4% | 0.93 | -594.00 | -1812.00 | -1280.00 | -2309.00 |
| Two-Yang-One-Yin | MNQ=F | Tested | 221 | 35.3% | 0.80 | -2923.50 | -4030.50 | -3365.50 | -4028.50 |
| Two-Yang-One-Yin | MGC=F | Tested | 210 | 39.0% | 0.85 | -2010.00 | -4423.00 | -2430.00 | -3060.00 |
| Two-Yang-One-Yin | MBT=F | Tested | 215 | 42.3% | 0.71 | -1978.00 | -2458.00 | -2408.00 | -3053.00 |
| Two-Yang-One-Yin | M2K=F | Tested | 224 | 46.9% | 0.85 | -856.00 | -2113.50 | -1304.00 | -1976.00 |
| RSI-Divergence | MNQ=F | Tested | 730 | 41.1% | 1.02 | 992.00 | -3605.00 | -468.00 | -2658.00 |
| RSI-Divergence | MGC=F | Tested | 742 | 37.9% | 0.86 | -6442.00 | -7438.01 | -7926.00 | -10152.00 |
| RSI-Divergence | MBT=F | Tested | 865 | 48.9% | 0.98 | -485.00 | -1882.00 | -2215.00 | -4810.00 |
| RSI-Divergence | M2K=F | Tested | 726 | 47.7% | 0.82 | -3498.00 | -3636.00 | -4950.00 | -7128.00 |
| 50-20-Pullback | MNQ=F | Tested | 452 | 42.3% | 1.04 | 1055.50 | -2650.00 | 151.50 | -1204.50 |
| 50-20-Pullback | MGC=F | Tested | 467 | 42.4% | 1.03 | 783.00 | -2470.00 | -151.00 | -1552.00 |
| 50-20-Pullback | MBT=F | Tested | 551 | 47.4% | 0.97 | -452.00 | -1931.50 | -1554.00 | -3207.00 |
| 50-20-Pullback | M2K=F | Tested | 475 | 51.2% | 0.93 | -749.00 | -2946.00 | -1699.00 | -3124.00 |
| Stair-Pattern | MNQ=F | Tested | 344 | 42.7% | 1.11 | 2078.50 | -1650.00 | 1390.50 | 358.50 |
| Stair-Pattern | MGC=F | Tested | 356 | 43.5% | 1.15 | 2843.01 | -2290.00 | 2131.01 | 1063.01 |
| Stair-Pattern | MBT=F | Tested | 380 | 55.0% | 1.49 | 4347.00 | -731.00 | 3587.00 | 2447.00 |
| Stair-Pattern | M2K=F | Tested | 313 | 49.8% | 1.09 | 715.49 | -1586.50 | 89.49 | -849.51 |
| TTFM | MNQ=F | N/A | — | — | — | — | — | — | — |
| TTFM | MGC=F | N/A | — | — | — | — | — | — | — |
| TTFM | MBT=F | N/A | — | — | — | — | — | — | — |
| TTFM | M2K=F | N/A | — | — | — | — | — | — | — |
| CRT | MNQ=F | Tested | 713 | 44.3% | 1.14 | 5542.50 | -2597.50 | 4116.50 | 1977.50 |
| CRT | MGC=F | Tested | 713 | 45.4% | 1.19 | 7091.99 | -3113.00 | 5665.99 | 3526.99 |
| CRT | MBT=F | Tested | 914 | 54.6% | 1.45 | 9454.50 | -1189.50 | 7626.50 | 4884.50 |
| CRT | M2K=F | Tested | 730 | 49.5% | 1.02 | 302.49 | -3600.00 | -1157.51 | -3347.51 |
| Kell-Cycle | MNQ=F | Tested | 391 | 38.6% | 0.92 | -1830.00 | -3777.50 | -2612.00 | -3785.00 |
| Kell-Cycle | MGC=F | Tested | 412 | 36.4% | 0.81 | -4817.00 | -5652.00 | -5641.00 | -6877.00 |
| Kell-Cycle | MBT=F | Tested | 546 | 45.4% | 0.88 | -1872.00 | -2457.50 | -2964.00 | -4602.00 |
| Kell-Cycle | M2K=F | Tested | 422 | 54.3% | 1.22 | 2030.99 | -772.50 | 1186.99 | -79.01 |
| YW Indicator | MNQ=F | N/A | — | — | — | — | — | — | — |
| YW Indicator | MGC=F | N/A | — | — | — | — | — | — | — |
| YW Indicator | MBT=F | N/A | — | — | — | — | — | — | — |
| YW Indicator | M2K=F | N/A | — | — | — | — | — | — | — |
| TTrades Model | MNQ=F | No trades | 0 | — | — | 0.00 | 0.00 | 0.00 | 0.00 |
| TTrades Model | MGC=F | No trades | 0 | — | — | 0.00 | 0.00 | 0.00 | 0.00 |
| TTrades Model | MBT=F | N/A | — | — | — | — | — | — | — |
| TTrades Model | M2K=F | No trades | 0 | — | — | 0.00 | 0.00 | 0.00 | 0.00 |
| OCS BTC 5m | MNQ=F | N/A | — | — | — | — | — | — | — |
| OCS BTC 5m | MGC=F | N/A | — | — | — | — | — | — | — |
| OCS BTC 5m | MBT=F | N/A | — | — | — | — | — | — | — |
| OCS BTC 5m | M2K=F | N/A | — | — | — | — | — | — | — |
| Argon Gold SOP | MNQ=F | N/A | — | — | — | — | — | — | — |
| Argon Gold SOP | MGC=F | No trades | 0 | — | — | 0.00 | 0.00 | 0.00 | 0.00 |
| Argon Gold SOP | MBT=F | N/A | — | — | — | — | — | — | — |
| Argon Gold SOP | M2K=F | N/A | — | — | — | — | — | — | — |

![各策略與商品的毛損益熱圖](pnl_heatmap.png)

## 執行規則與成本

每格獨立測試，不合併不同商品或策略。每次訊號須由已收線的 5 分鐘 K 確認，於下一根可用 5 分鐘 K 的開盤價進場；每格採 12 根訊號冷卻，最多持有 48 根 5 分鐘 K。冷卻期短於最長持有窗，因此同一策略×商品格可能同時有多筆未平倉交易；這不是單一持倉資金曲線。最大已實現回撤按平倉時間排序，同一時間平倉的損益先合併後計算，不代表可直接投入的資金曲線。停損／停利同根觸及時先計停損；持倉期間若開盤跳空越過停損，按該根開盤價退出。沒有在 48 根內觸及者按最後一根收盤退出，損益限制在名目停損／目標範圍內。

每口美元／點乘數為 MNQ $2、MGC $10、M2K $5，取自倉庫合約設定；MBT 按 CME 0.10 BTC 合約單位換算為每個 BTC 指數點約 $0.10／口。因此本次停損／目標價格距離分別是 MNQ 50／75 點、MGC 10／15 點、MBT 1,000／1,500 點、M2K 20／30 點。[7] [8] [9]

毛損益不扣佣金、交易所費用、點差或一般滑價。淨損益敏感度欄分別扣除每筆往返 $2 或 $5；它們只是假設，不代表實際成本。若開盤跳空穿越停損，單筆虧損可能大於名目 $100。沒有提供初始資金，所以不計報酬率百分比。

## 策略覆蓋與資料限制

八個倉庫通用 5 分鐘偵測器（H-Pattern、3-Pushes、Two-Yang-One-Yin、RSI-Divergence、50-20-Pullback、Stair-Pattern、CRT、Kell-Cycle）按 `yw_backtest.py` 呼叫規則測試。3-Pushes 的 `up/down` 映射為 `long/short`；CRT 的 `bullish/bearish` 映射為 `long/short`。CRT 只使用已完成的 4 小時 K，避免尚未收線的高週期資料造成前視偏誤。[1] [2] [3] [4]

TTrades Model 由倉庫 `ttrades_btc.py` 的 H4 C2/C3、M15 CISD、EQ、D1 EMA50、日內 profile 過濾重建；使用 2 年日線資料作 EMA50 暖機，排除當日未完成 D1，並每個 H4 swing 僅保留首次可交易訊號。它的結構停損有效性仍作為訊號門檻，但出場改用本次共同 $100／$150 規則。這是對程式規則的回測適配，不代表 TTFM。[5]

TTrades Model × MBT=F 列為 N/A：本次 2 年 Yahoo `MBT=F` 日線查詢只回傳 1 根（2026-12-08），不足以滿足程式 D1 EMA50 gate 至少 60 根日線的資料要求；因此未生成訊號或交易，並非策略無交易。

Argon Gold SOP 只在 MGC=F 測試；其他三個商品 N/A。測試保留程式的 1 小時趨勢、15 分鐘箱體、5 分鐘確認及原始 $5 價格停損上限訊號門檻，出場採本次共同美元停損／目標，並不等同原始 SOP 的逐筆結構止損。[6]

TTFM 四個商品均 N/A：雖有文件化概念，但沒有與 TTrades Model 程式不同、可直接執行的專屬回測規則；不把 TTrades 程式代替 TTFM。YW Indicator 四個商品均 N/A：倉庫的 B1 是另一策略，不能代替。OCS BTC 5m 四個商品均 N/A：程式限定 BTC-USD，這次指定的是 CME 期貨，故不把現貨邏輯移植到未列明合約。[1] [5] [10]

5 分鐘 OHLCV 取自 Yahoo Finance 連續期貨資料，`period=60d`、`interval=5m`、`auto_adjust=True`；各商品的快取檔、SHA-256、行數與起訖時間列於 `run_manifest.json`。以共同時點裁切 60 個日曆日，較早的快取列只用作技術指標暖機。單一供應商的連續期貨歷史價不等同特定到期月可成交價格；此測試沒有重建換月交易、歷史 bid/ask、保證金或實際成本。[11] [12] [13] [14]

策略程式版本：Git `d9ee3599e1d222dcc973ccc6ad71835698446e90`（執行前工作樹狀態 `clean`）。回測結果是歷史假設模擬，不是實盤績效或交易指令；未做參數最佳化、樣本外切分或跨商品資金組合。

## 可重現檔案

- `summary_13x4.csv`：52 格彙總，包括 N/A 原因與成本敏感度。
- `trade_log.csv`：逐筆訊號、入場、出場與毛損益。
- `run_manifest.json`：資料版本、時間邊界、合約乘數、執行及成本假設。
- `backtest_13x4.py`：本次回測執行程式。

## References

[1]: https://github.com/yip-lgtm/YW-concept-ki7409/blob/d9ee359/docs/STRATEGY-CATALOG.md "Repository strategy catalog at the tested revision"
[2]: https://github.com/yip-lgtm/YW-concept-ki7409/blob/d9ee359/automation/src/yw_backtest.py "Repository 5-minute backtest router and fill simulation"
[3]: https://github.com/yip-lgtm/YW-concept-ki7409/blob/d9ee359/automation/src/yw_indicators.py "Repository base strategy detectors"
[4]: https://github.com/yip-lgtm/YW-concept-ki7409/blob/d9ee359/automation/src/yw_indicators_extra.py "Repository CRT, Stair, and Kell detectors"
[5]: https://github.com/yip-lgtm/YW-concept-ki7409/blob/d9ee359/automation/scripts/ttrades_btc.py "Repository TTrades Fractal model"
[6]: https://github.com/yip-lgtm/YW-concept-ki7409/blob/d9ee359/automation/src/yw_indicators_argon.py "Repository Argon Gold SOP detector"
[7]: https://github.com/yip-lgtm/YW-concept-ki7409/blob/d9ee359/automation/config/contract_specs.json "Repository micro futures price multipliers"
[8]: https://www.cmegroup.com/markets/cryptocurrencies/bitcoin/micro-bitcoin "CME Micro Bitcoin futures contract specifications"
[9]: https://www.cmegroup.com/education/lessons/micro-bitcoin-futures-product-overview "CME Micro Bitcoin futures product overview"
[10]: https://github.com/yip-lgtm/YW-concept-ki7409/blob/d9ee359/automation/src/ocs_btc_5m.py "Repository OCS BTC 5-minute implementation"
[11]: https://finance.yahoo.com/quote/MNQ%3DF/history/ "Yahoo Finance MNQ futures history"
[12]: https://finance.yahoo.com/quote/MGC%3DF/history/ "Yahoo Finance MGC futures history"
[13]: https://finance.yahoo.com/quote/MBT%3DF/history/ "Yahoo Finance MBT futures history"
[14]: https://finance.yahoo.com/quote/M2K%3DF/history/ "Yahoo Finance M2K futures history"
