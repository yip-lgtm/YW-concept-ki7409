# RL Bandit Shadow Mode 原型（13 策略強化 v1）

Shadow mode = bandit 只記錄「入／唔入」決定同學習，**唔執行任何交易**。
呢個原型用現有 backtest trade log 做 walk-forward 驗證，證明佢贏到
take-all 先至有資格談下一步。**唔係交易建議，唔保證回報。**

## 數據

來源：`automation/reports/strategy_ranking/13x4_parameter_search_2026-12-08/baseline_trade_log.csv`
（只下載 CSV 數據，冇 clone repo、冇執行任何 repo code）

- 13,859 單，2026-10-09 至 2026-12-08，5 分鐘訊號，1 口，名義 SL $100／TP $150
- **只有 8 個策略有 baseline 交易**：CRT（3,070）、RSI-Divergence（3,063）、
  50-20-Pullback（1,945）、Kell-Cycle（1,771）、3-Pushes（1,495）、
  Stair-Pattern（1,393）、Two-Yang-One-Yin（870）、H-Pattern（252）。
  其餘 5 個（B1、B1 3合1、OCS BTC 5m、TTrades、Argon Gold）喺呢份 log
  入面冇交易，bandit 暫時學唔到佢哋，要靠 live／paper 數據補。
- 4 個品種 MNQ／MGC／MBT／M2K → 32 個 arm（策略 × 品種）
- 欄位：strategy、ticker、direction、signal/entry/exit 時間（ET）、
  entry/stop/target/exit 價、exit_type、bars_held、gross_pnl_points、
  gross_pnl_usd、R_multiple_vs_nominal_100、strategy_detail
- **三重障礙標籤現成對應**：exit_type = target（2,948 單，上障礙 +1.5R）、
  stop（4,667 單，下障礙 −1R）、time_exit_48_bars（6,047 單，垂直障礙），
  另有 gap 變體 197 單。唔使重新標籤。
- **有嘅 context 特徵**：策略、品種、方向、入場時間（可推 session）。
  `strategy_detail` 係 detector 內部 dict 字串，v1 未解析。
- **冇嘅特徵（唔估、唔作）**：ATR／波幅 regime、DXY、HTF 訂單流、
  紅綠燈、新聞、Apex buffer。呢啲要接 live feed 先有。
- 全期 gross 合共 +$8,311，但扣 $5／單成本後 net = **−$60,984**。
  成本係成敗關鍵：只有 CRT 同 Stair 扣成本後仍然正數。

## 方法

- Arm = 策略 × 品種（32 個）；contextual 版再加 session（128 個）
- 動作 = 每個訊號入／唔入
- 回報 = net R = gross_pnl_usd/100 − 0.05（$5 成本／$100 風險）。
  用 Normal 後驗學 net R 均值，唔用 Beta 學勝率——因為賠率唔對稱
  （+1.5R／−1R／時間出場介乎中間），勝率本身會誤導。
- Thompson Sampling：先驗均值 0、先驗強度 20 個偽觀察、sigma = 1R；
  後驗抽樣 > 0 先入。另有 UCB、greedy（後驗均值 > 0 先入）、
  tempered TS（探索減半）、forgetting decay（0.995，舊數據貶值）變體對照。
- **Full feedback**：入唔入都用結果更新後驗。呢個同 shadow mode
  paper tracking 一致（唔入嘅訊號都模擬跟蹤）；如果 live 唔跟蹤
  跳過嘅訊號，學習速度會慢好多，要留意。
- Walk-forward：按入場時間排序，決定只用過去數據，冇 lookahead。
  ⚠️ 2026-12-13 審核：原本嘅 walk-forward 有一個**時序漏洞**——每單嘅結果
  一入到序列就即刻摺入後驗，但呢個數據持倉中位 **180 分鐘**（p90 245 分鐘），
  所以 **93.6% 嘅決定**都用咗一單**仲未平倉**嘅結果。嚴格版（後驗只會包含
  決定嗰刻已經平咗嘅單）喺 `results.json` 嘅 `strict_no_lookahead` 段：
  TS arm −$8,371（原版 −$6,371）、TS tempered −$4,589（−$2,032）、
  greedy+decay −$5,989（−$379）。**兩套數都輸畀靜態 CRT+Stair（+$3,988）**，
  結論唔變，但原版高估咗 bandit 本身。
  頭 20%（2,771 單）係 warm-up（照入、照學），所有 headline 指標
  只計之後 80% 評估窗（11,088 單，2026-10-21 至 2026-12-08），
  bandit 同 baseline 用同一窗口。隨機性方法跑 20 個 seed 報均值。

## 結果（評估窗，扣 $5／單）

| 方法 | 入單 | 入單率 | Net PnL | Net R | 勝率 | Max DD |
|---|---:|---:|---:|---:|---:|---:|
| Take-all（全入） | 11,088 | 100% | **−$56,144** | −561.4R | 43.7% | $57,341 |
| CRT + Stair only（靜態規則） | 3,594 | 32.4% | **+$3,988** | +39.9R | 46.3% | $9,236 |
| Thompson Sampling（arm） | 3,545 | 32.0% | −$6,371 ± $3,364 | −63.7R | 45.0% | $11,403 |
| Thompson tempered 0.5 | 3,258 | 29.0% | −$2,032 | −20.3R | 45.0% | $8,299 |
| Thompson + session context | 4,366 | 39.0% | −$12,429 | −124.3R | 44.0% | $15,658 |
| UCB（arm） | 10,750 | 97.0% | −$53,852 | −538.5R | 43.8% | $55,298 |
| Greedy 後驗均值 | 3,195 | 28.8% | −$1,068 | −10.7R | 44.8% | $7,503 |
| Greedy + decay 0.995 | 2,948 | 26.6% | −$379 | −3.8R | 45.1% | $5,930 |
| 隨機跳過（同入單率） | 3,544 | 32.0% | −$17,359 | −173.6R | 44.0% | $19,636 |
| Oracle（事後揀 arm，上限參考） | 2,581 | 23.3% | +$11,817 | +118.2R | 48.0% | $4,848 |

逐策略（評估窗，TS seed 0）：bandit 過濾最有效係止血——
RSI-Divergence 由 take-all −$21,663 減到 −$1,065（跳過 2,278／2,461 單）、
Kell-Cycle −$13,257 → −$1,824、Two-Yang −$9,058 → −$1,377。
代價係探索成本：CRT 只入咗 1,585／2,468 單，利潤由 +$2,462 減到 +$1,757；
Stair 由 +$1,526 變 −$151。

學到嘅 arm 後驗（全期）：最強係 Stair|MBT（均值 +0.064R）、CRT|MBT
（+0.053R）、CRT|MGC（+0.050R）、CRT|MNQ（+0.028R）；最弱 H-Pattern|MNQ
（−0.336R）、Two-Yang|MNQ（−0.182R）、Kell|MGC（−0.166R）。完整表喺
`results.json`。

## 誠實結論

1. **Bandit 大贏 take-all**（−$6,371 vs −$56,144，改善約 $49.8k），
   亦贏同入單率嘅隨機跳過（−$17,359），證明過濾本身有訊號，唔係
   純粹少入單。
2. **但未贏到簡單嘅「只做 CRT + Stair」靜態規則**（+$3,988）。
   探索成本同 regime 轉變食咗個 edge；greedy + decay 最接近
   （−$379，max DD 亦最低 $5,930），但仍然係負數。
3. Session context 版更差：128 個 arm 將數據切得太碎，學唔切。
   Context 要加，但要用分層先驗／特徵模型，唔係硬切 arm。
4. UCB 喺呢個設定幾乎唔跳單（97% 入單率），探索獎勵太大，
   唔適合 take/skip 呢種負期望 arm 佔多數嘅場景。
5. Oracle 上限 +$11,817 顯示 arm 選擇有空間，但嗰個係事後答案，
   唔可以當預期。

即係：**而家唔應該用 bandit 決定實盤入唔入**。佢證明咗「自動止血」
方向啱，但 edge 太薄，要 live shadow 數據同真正 context 特徵先有機會
贏靜態規則。

## 限制

- 純 backtest 數據（60 日、單一 regime 段），冇滑價／跳空成交模型，
  $5 成本係假設；live 結果可以完全唔同。
- 冇 ATR、DXY、HTF 訂單流、紅綠燈、buffer 等 context，v1 只係
  arm 級學習，唔係真正 contextual。
- Full feedback 假設跳過嘅訊號都有 paper 結果；live 要刻意跟蹤先成立。
- 5 個策略冇數據；H-Pattern 只有 252 單，後驗好唔穩。
- 參數（先驗 20、decay 0.995、tempered 0.5）係合理預設，唔係調出嚟嘅
  最優；喺同一窗口反覆調參會過度擬合，所以全部變體照報，唔揀最好睇嗰個。
- Reward v1 只計 net R，未加 drawdown／50% consistency／buffer 懲罰。

## 下一步（按重要性）

1. **Live shadow 接駁**：將 bandit 接去現有訊號流（dashboard／bot 掃描），
   每個訊號記錄 arm、context、決定、paper 結果，跑至少 2–4 星期，
   同「CRT+Stair only」同 take-all 即時對照。呢個係證明有冇 live edge
   嘅唯一方法，亦補齊 5 個冇 backtest 數據嘅策略。
2. **加真 context 特徵**：ATR 百分位、session、DXY 方向、HTF 訂單流／
   紅綠燈（ERT 日誌已有欄位），用 LinUCB／分層先驗代替硬切 arm。
3. **Reward 加 Apex 約束**：buffer 消耗懲罰、最佳單日佔比（50%
   consistency）懲罰、入幾多戶嘅動作，令 agent 學識保護最細 buffer 戶。
4. 之後先考慮 SL/TP 變體選擇同 PPO——數據量未夠之前唔好上深度 RL。

## 獨立驗證（2026-12-13）

有人用**另一份實作**（唔 import `bandit_shadow.py`）由頭重算：

- take-all −$56,144.03、CRT+Stair +$3,987.99、TS arm −$6,370.81 ——
  **同 `results.json` 完全一致**，seed 都對得上。
- 發現時序漏洞（見上面「方法」），量到 93.6% 嘅決定用咗未平倉嘅結果。
- 嚴格版重算：TS arm −$8,371、tempered −$4,589、greedy+decay −$5,989 ——
  同 `results.json` 嘅 `strict_no_lookahead` 段一致。
- **結論穩定**：所有變體、兩套規則，都輸畀靜態 CRT+Stair。

## 檔案

- `bandit_shadow.py` — 原型本體（numpy/pandas），`python3 bandit_shadow.py` 重跑
- `results.json` — 完整結果（各方法指標、逐策略、arm 後驗、嚴格版對照）
- `README.md` — 本文件
- 數據：`automation/reports/strategy_ranking/13x4_parameter_search_2026-12-08/baseline_trade_log.csv`
  ⚠️ 2026-12-13 審核修正：呢份 CSV **冇 commit 落本目錄**（13,859 行），
  所以之前 `python3 bandit_shadow.py` 喺 repo 入面根本 run 唔到（FileNotFoundError）。
  而家腳本會先搵本目錄、再 fallback 去上面嗰個 backtest 寫出嘅副本，
  終於可以由 repo 直接重跑。
