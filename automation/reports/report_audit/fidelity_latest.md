# Report audit - strategy fidelity

Whether each detector implements the SOP it is documented against.

**0 red** - 1 amber - 0 ok

red = the recomputed value disagrees with the reported value.
amber = a number with no data file to check it against.

## Amber - cannot be verified

| Family | Subject | Check | Expected | Reported |
|---|---|---|---|---|
| strategy_fidelity | Argon Gold (argon-gold) | implements the SOP | the SOP implemented in code | partial (score 58) |

- **Argon Gold (argon-gold)** - missing: Model A is not checked relative to the prior M15 secondary low; it only sweeps the 15M box low., Model A does not support the specified short-side mirror-image sweep/rejection logic; the same bullish function is used for shorts., Model B does not verify the required M5 downtrend sequence of consecutive Lower Highs and Lower Lows before the double bottom.; diverges: The scan window evaluates each candidate trigger bar, but the confirmation models always inspect only the final two or final eight M5 bars, so Model A or B confirmation is not aligned with the candidate trigger bar and stale triggers can be accepted., Entry is reported at the current close even when the qualifying trigger occurred up to six bars earlier, rather than immediately on market after that trigger bar closes; this also changes the risk, breakeven, and target levels., The stop-distance cap is checked against the trigger-bar body edge, but after switching entry to the current close the final risk is recomputed without rechecking it against $5.00.
