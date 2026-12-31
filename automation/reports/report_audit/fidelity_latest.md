# Report audit - strategy fidelity

Whether each detector implements the SOP it is documented against.

**1 red** - 0 amber - 0 ok

red = the recomputed value disagrees with the reported value.
amber = a number with no data file to check it against.

## Red - does not add up

| Family | Subject | Check | Expected | Reported |
|---|---|---|---|---|
| strategy_fidelity | Argon Gold (argon-gold) | implements the SOP | the SOP implemented in code | divergent (score 48) |

- **Argon Gold (argon-gold)** - missing: Model A does not require price to pull back into the value zone or reach an M15 prior secondary low before the sweep., Model B does not explicitly require the M5 decline to consist of consecutive Lower High + Lower Low structure., The SOP's 15M box-break entry flow is not faithfully enforced per trigger bar: the box is built once from the same completed 15M bars for the entire six-bar scan window, rather than resolving the box that preceded each candidate trigger bar.; diverges: The confirmation models are evaluated against the fixed current frame's final bars, not the bars surrounding the specific candidate trigger bar. A stale trigger can therefore be paired with a later Model A or Model B structure and still qualify., The stop-distance check is performed against the trigger bar's body edge, but the reported entry is changed to the current close and risk is recomputed without reapplying the $5 cap. A qualifying stale trigger can therefore return a current-close risk greater than $5.00., The trigger bar must break the box, but Model A and Model B confirmation structures are not required to occur on or before that trigger bar in the same sequence; they can come from unrelated recent bars.
