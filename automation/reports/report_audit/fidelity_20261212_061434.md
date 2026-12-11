# Report audit - strategy fidelity

Whether each detector implements the SOP it is documented against.

**0 red** - 1 amber - 0 ok

red = the recomputed value disagrees with the reported value.
amber = a number with no data file to check it against.

## Amber - cannot be verified

| Family | Subject | Check | Expected | Reported |
|---|---|---|---|---|
| strategy_fidelity | Argon Gold (argon-gold) | implements the SOP | the SOP implemented in code | partial (score 55) |

- **Argon Gold (argon-gold)** - missing: Model B does not verify the required M5 downtrend sequence of Lower High + Lower Low before the double bottom., Model B does not require the double bottom to occur at the support/value zone, and the model is accepted independently of a box breakout., Model A is not implemented symmetrically for shorts; `_model_a_sweep_rejection` only detects a downside sweep, bullish pin bar, and bullish engulfing.; diverges: The trigger-bar window is not actually tied to the candidate bar: `_evaluate_bar(last, df_5m, box, direction)` passes the entire dataset to Models A and B, which inspect only the final two or final eight M5 bars. Thus a historical trigger bar can qualify based on unrelated, later confirmation bars., For Model B, the code only compares two adjacent lows with a 0.2% tolerance and checks a close above the highest high between them; it does not establish the preceding Lower High/Lower Low downtrend or a genuine structural break relative to an established LH., The stop cap is checked against the trigger body-to-stop distance before entry, but after entry is changed to the current close it is recomputed without reapplying the $5 cap. A qualifying stale trigger whose current-close risk exceeds $5 is still returned.
