# Report audit - strategy fidelity

Whether each detector implements the SOP it is documented against.

**1 red** - 0 amber - 0 ok

red = the recomputed value disagrees with the reported value.
amber = a number with no data file to check it against.

## Red - does not add up

| Family | Subject | Check | Expected | Reported |
|---|---|---|---|---|
| strategy_fidelity | Argon Gold (argon-gold) | implements the SOP | the SOP implemented in code | divergent (score 58) |

- **Argon Gold (argon-gold)** - missing: Model A's sweep/rejection sequence is not resolved relative to each candidate trigger bar; the detector always examines the final two bars, so an earlier trigger can be validated by a later rejection candle., Model A does not require the sweep to pierce the prior M15 secondary low or another explicitly identified liquidity level; it uses only the box low., Model B does not verify the required M5 downtrend of consecutive Lower Highs and Lower Lows, nor that the downtrend stopped before the double bottom.; diverges: The detector reports an entry at the current close even when the qualifying trigger occurred up to six M5 bars earlier, rather than entering at market on the confirming bar's close as documented., The stop-distance cap is checked using the trigger bar's body edge, but the reported stop risk is later recalculated from the current close; that later risk is not rechecked against the $5 cap., The confirmation models are evaluated against fixed final-window data rather than the data available at each candidate trigger, allowing future bars to confirm historical trigger bars.
