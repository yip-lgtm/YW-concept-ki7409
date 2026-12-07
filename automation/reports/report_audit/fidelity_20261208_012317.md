# Report audit - strategy fidelity

Whether each detector implements the SOP it is documented against.

**0 red** - 1 amber - 0 ok

red = the recomputed value disagrees with the reported value.
amber = a number with no data file to check it against.

## Amber - cannot be verified

| Family | Subject | Check | Expected | Reported |
|---|---|---|---|---|
| strategy_fidelity | Argon Gold (argon-gold) | implements the SOP | the SOP implemented in code | partial (score 62) |

- **Argon Gold (argon-gold)** - missing: Model B never verifies the required preceding M5 downtrend consisting of consecutive Lower High and Lower Low structure., Model B does not verify that the second bottom formed after the downtrend stopped making new lows; it only compares two fixed-position lows., Model B's bullish-engulfing detection requires the preceding candle to be bearish, whereas the SOP's Model A bullish-engulfing condition is not limited to that preceding-bear requirement.; diverges: Model A is required to sweep a relevant prior low/value-zone level and then reject; the implementation substitutes the 15M box low as its swept level, which can materially change the setup., The model confirmation is not evaluated relative to each candidate trigger bar. The helper functions always inspect the final two or final eight rows of df_5m, so older bars in the six-bar trigger window are checked against present/future confirmation data., The stop-distance gate is applied inside _evaluate_bar using the candidate body's extreme as entry, but detect_argon_gold then resets entry to the current close and recalculates risk without applying the >$5 cap again.
