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

## v2：Live shadow（2026-12-13 已接駁）

上面「下一步」嘅 1–3 項已經落地。v1 嘅結論（bandit 喺 backtest 贏唔到
靜態 CRT+Stair，唔應該入實盤）**冇變**：v2 仍然係 shadow only，
live 系統點 trade 一個訊號都冇改過。

### 接駁點

| 來源 | 覆蓋 | 寫入 |
|---|---|---|
| `automation/scripts/live_scan.py` | 12 個 detector：B1、B1-3in1、OCS-BTC-5m、Argon-Gold 喺入面 | `live/intents.jsonl` |
| `automation/scripts/ttrades_btc.py` | TTrades Fractal base | `live/intents_ttrades.jsonl` |
| `automation/scripts/ttrades_l_strategies.py` | TTrades L12 / L13 / L14 | `live/intents_ttrades.jsonl` |

每個訊號寫低：**arm**（策略 × 品種）、**context**（當刻嘅特徵）、
**決定**（邊個 policy 會點揀）、**paper 結果**（之後平咗倉先寫）。
全部喺 `automation/rl_bandit_shadow/live/`。

### 三本紙上帳（同一批訊號，同一隻 sizing）

- `bandit` — 政策會入嘅單
- `take_all` — live 系統實際入嘅單（即係 baseline）
- `crt_stair_only` — 靜態規則書

報告喺 `live/report_latest.md` 同 `report_latest.json`，dashboard 亦有
一段（`docs/dashboard-data.json` → `bandit_shadow`）。

### 真 context 特徵

| 特徵 | 狀態 | 備註 |
|---|---|---|
| ATR 百分位 | **真實** | 用 live scan 本身攞返嗰份 5m DataFrame 計，零額外請求 |
| session | **真實** | ET 鐘數分四桶，同 v1 prototype 一致 |
| DXY 方向 | **真實** | DX=F 60 分鐘 bar，方向 = ±1／0（0.1% 死區），cache 60 分鐘 |
| HTF 訂單流 | **未接** | repo 內搵唔到 ERT 日誌；做成可插拔 feed |
| 紅綠燈 | **未接** | 同上 |

feed 嘅檔案路徑喺 `automation/config/bandit_shadow.json` → `context.ert_log_path`，
或者用環境變數 `YW_ERT_LOG` 覆蓋。讀嘅欄位名有限：`red_green`（或
`traffic_light`／`light`）同 `htf_flow`（或 `order_flow`／`flow`）。
**檔案唔喺度嗰陣，兩個特徵會記低做 missing（用中性值插值），唔會扮有數。**

### 分層先驗 + LinUCB

- `hier_ts`（預設）：bucket（arm+session）→ arm → strategy → global prior。
  冇自己數據嘅 arm 攞策略嘅估計，冇數據嘅策略攞 global prior——
  呢個就係 v1 結論第 3 點講嘅「用分層先驗代替硬切 arm」，
  亦係 5 個冇 backtest 數據嘅策略有得學嘅前提。
- `linucb`：ridge + UCB，特徵係（策略 one-hot、品種 one-hot、上面 5 個
  context 特徵）。兩個 policy 都會記低，低噪音對照。

### Reward 加 Apex 約束

- **buffer 消耗懲罰**：Apex 日蝕限額（`ops_dd_hold.json`）仲剩幾多可以
  蝕；risk 大過 buffer 嘅單會被罰，罰多少同 buffer 幾薄成正比。
- **50% consistency 懲罰**：最佳單日佔總利潤超過 50% 就罰。
  用嘅係**成本書**嘅逐日 P/L（settlement 嘅 day P/L 為準，未平盤嘅日子
  用 live book 實際數），唔會重複計算。
- **入幾多戶嘅動作**：動作包含分幾多戶食今次風險，buffer 最細嘅戶唔會
  被派單。⚠️ repo 而家**只有一個 Apex 戶口**（PAAPEX…091），所以呢個
  動作暫時得「跳過／入呢個戶」兩個選擇；機制已經寫好，第二個戶口
  出現就自動生效。

### 對帳層

`live/report_latest.json` 有 `reconciliation`：shadow 嘅 paper 結果
對 live book 嘅同一個 signal_id（入場價、SL、T2、units、usd_per_point、
risk_usd 全部要對得上，R 同美元都要對得上）。
paper 出場邏輯同 `live_scan_tracker.check_position_exit` 一致，
`test_live_shadow.py` 逐 bar 對過。數對唔上就係 shadow 個 harness 有
問題，唔會被掩蓋。

### 誠實限制（v2 仍然有）

- **ERT 日誌搵唔到**：HTF 訂單流同紅綠燈兩個特徵仲係 missing。
- **只有一個戶口**：「入幾多戶」暫時無咗第二個戶口測試。
- **TTrades sizing 唔同**：TTrades 自己用佢嘅 risk model，shadow 用
  canonical $100 風險 sizing，兩者唔可以直接比數。
- **樣本仲未夠**：每個 arm 至少要 20–30 單先穩陣，2–4 星期之後
  先有第一個可以信嘅結論。
- live shadow 係 paper 帳：真實滑價、跳空、部分成交都冇模型。

## 下一步（2026-12-13 之後）

1. **跑滿 2–4 星期**，睇 `report_latest.md` 三本紙上帳嘅差距，
   同埋 `reconciliation` 係咪 0 mismatch。
2. **接 ERT 日誌**：一有檔案就填 `context.ert_log_path`，
   兩個 missing 特徵即刻變真實。
3. **加第二個 Apex 戶口**（如果有），buffer 動作即刻有得試。
4. 之後先考慮 SL/TP 變體選擇同 PPO——數據量未夠之前唔好上深度 RL。

## 獨立驗證（2026-12-13）

有人用**另一份實作**（唔 import `bandit_shadow.py`）由頭重算：

- take-all −$56,144.03、CRT+Stair +$3,987.99、TS arm −$6,370.81 ——
  **同 `results.json` 完全一致**，seed 都對得上。
- 發現時序漏洞（見上面「方法」），量到 93.6% 嘅決定用咗未平倉嘅結果。
- 嚴格版重算：TS arm −$8,371、tempered −$4,589、greedy+decay −$5,989 ——
  同 `results.json` 嘅 `strict_no_lookahead` 段一致。
- **結論穩定**：所有變體、兩套規則，都輸畀靜態 CRT+Stair。

## CI 觸發可靠度（2026-12-13 實測）

`bandit-shadow.yml` 自己有 cron（`:13`、`:43`），但實測 **6 個鐘內一次都冇響**，
5 次 run 全部係手動 dispatch。同一個 repo 嘅排程全部被限流：
`live-scan` 每 1–3 個鐘先跑一次，`always-on-trigger` 每 8–12 個鐘先跑一次。
所以紙上帳嘅 resolve 延遲會由「幾分鐘」變成「幾個鐘」。

修法：三個 stall detector（`always-on-trigger`／`-2`／`-3`）而家都會檢查
`bandit-shadow.yml`，靜默超過 **90 分鐘**就 dispatch。
dispatch 會即刻產生一條 run 記錄，所以三個 detector 唔會為同一個空窗重複觸發。

後果（2026-12-13 18:23）：15:02 開、15:45 平嘅 Two-Yang BTC-USD 終於 resolve，
`outcomes.jsonl` 由 0 行變 1 行，reconciliation 1 matched / 0 mismatched。

## 報告語義（兩個易誤讀嘅欄位）

- `n_open` = **仲未平倉嘅紙上倉**，唔係「仲未 resolve 嘅 intent」。
  俾 gate 擋走嘅訊號（`paper_trade: false`）從來冇變成紙上倉，
  resolver 亦都唔會理佢，所以唔算 open；佢哋另外記喺 `n_blocked_unresolved`。
  （修正前 `n_open` 係 `len(intents) - len(resolved)`，會把擋走嘅單當成未平倉。）
- `profit_factor` = 毛利 ÷ 毛損。**冇虧損嗰陣係無限**，唔係一個好大嘅數字：
  之前用 epsilon 避除零，一單賺錢就印出 `156800000000.00`，
  睇落似個量度值但其實唔係。JSON 寫 `null`，Markdown 寫 `inf`。

## CI 觸發：由掃描叫醒 tracker（2026-12-13 21:40）

量咗 repo 每個 workflow 過去 24 個鐘嘅排程間隔，中位數全部係 **10–14 個鐘**，
而 cron 本身寫嘅係 5／15 分鐘。唔止 bandit-shadow：live-scan、always-on-trigger、
dashboard、unified-pipeline 全部一樣。18:00 之後成個 repo 只行過 9 個 run，
其中 3 個係日／週 cron（仲要遲 15 個鐘先行）。

即係話：**靠 cron 推紙上帳係行唔通嘅**，三個 stall detector 自身都唔行，
所以佢哋「監察 bandit-shadow」根本冇得執行。

改法：**掃描直接叫醒 tracker**。`live-scan.yml` 同 `unified-pipeline.yml` 嘅掃描 job
喺 push 咗 intents 之後 dispatch `bandit-shadow.yml`。掃描係產生 intent 嘅嗰個
workflow，所以「有新訊號」同「紙上帳更新」而家綁埋一齊，唔再靠 cron。

配套改動：

- tracker 嘅 checkout 改成 `ref: main`（原本係用「建立 run 嗰刻嘅 commit」），
  否則 tracker 睇唔到掃描啱啱 push 嘅 intents，報告慢一個 cycle。
- tracker 改用自己嘅 concurrency group（唔再同其他 workflow 爭 `push-main`）。
  GitHub 會喺同一 group 有新 run 嘅時候**取消排隊中**嘅舊 run，
  push-main 咁繁忙，tracker 之前就係咁被食咗。
- tracker 嘅 push 加咗重試（fetch → rebase → push，最多 5 次）。
  ledger 每次都由 intents 重建，所以漏推只會遲個報告，唔會漏咗一單。

三個 stall detector 仍然保留做後備（靜默超過 90 分鐘就 dispatch），
但而家唔再係唯一嘅觸發點。

## 檔案

- `bandit_shadow.py` — v1 原型本體（numpy/pandas），`python3 bandit_shadow.py` 重跑
- `results.json` — v1 完整結果（各方法指標、逐策略、arm 後驗、嚴格版對照）
- `../src/live_shadow.py` — v2 live shadow ledger（記錄決策、紙上出場、報告）
- `../src/bandit_policy.py` — 分層先驗 Thompson + LinUCB
- `../src/bandit_context.py` — context 特徵（ATR 百分位／session／DXY／外部 feed）
- `../src/apex_buffer.py` — Apex buffer、consistency 懲罰、戶口分配
- `../scripts/bandit_shadow_update.py` — 解 paper 倉、重建後驗、出報告
- `../scripts/test_live_shadow.py` — 離線 self-test（無網絡、無 API key）
- `live/` — ledger（intents／outcomes／state／report），CI 每 run commit
- `README.md` — 本文件
- 數據：`automation/reports/strategy_ranking/13x4_parameter_search_2026-12-08/baseline_trade_log.csv`
  ⚠️ 2026-12-13 審核修正：呢份 CSV **冇 commit 落本目錄**（13,859 行），
  所以之前 `python3 bandit_shadow.py` 喺 repo 入面根本 run 唔到（FileNotFoundError）。
  而家腳本會先搵本目錄、再 fallback 去上面嗰個 backtest 寫出嘅副本，
  終於可以由 repo 直接重跑。
