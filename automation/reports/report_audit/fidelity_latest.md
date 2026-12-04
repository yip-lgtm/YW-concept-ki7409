# Report audit - strategy fidelity

Whether each detector implements the SOP it is documented against.

**0 red** - 1 amber - 0 ok

red = the recomputed value disagrees with the reported value.
amber = a number with no data file to check it against.

## Amber - cannot be verified

| Family | Subject | Check | Expected | Reported |
|---|---|---|---|---|
| strategy_fidelity | Argon Gold (argon-gold) | implements the SOP | the SOP implemented in code | partial (score 42) |

- **Argon Gold (argon-gold)** - missing: 模型 A 的確認 K 必須對應實際觸發突破箱體的 M5 K 線；程式只檢查整個資料尾端最後兩根 K，掃描歷史觸發窗時也可能使用不同時點的確認模型。, 模型 A 對反向做空所需的流動性掃蕩、上影 Pin Bar 或 Bearish Engulfing 沒有實作；共用同一個多頭模型函式。, 模型 B 沒有驗證規格要求的連續 Lower High + Lower Low 下跌小趨勢、雙底相近程度、停止創新低，以及 MSB 前的高點確為前 Lower High。; diverges: `_htf_bias` 用最近 6 根 1H 的最高點/最低點與更早 6 根比較，只驗證 HH+HL 或 LH+LL；規格要求明確確認多頭 HH+HL、空頭反之，沒有定義這段聚合門檻。, `_build_box` 只取固定 8 根已完成 15M K 的整體高低點，文件雖稱必須是箱體而非趨勢，程式完全未檢查是否持續創新極值或是否為橫向區間。, M5 實體突破判定使用 `body_top > box_high`／`body_bot < box_low`；規格要求「收盤實體突破」，應按收盤價是否越界判定，而非收盤在箱內但開盤越界亦可通過。
