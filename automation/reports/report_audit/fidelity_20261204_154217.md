# Report audit - strategy fidelity

Whether each detector implements the SOP it is documented against.

**1 red** - 0 amber - 0 ok

red = the recomputed value disagrees with the reported value.
amber = a number with no data file to check it against.

## Red - does not add up

| Family | Subject | Check | Expected | Reported |
|---|---|---|---|---|
| strategy_fidelity | Argon Gold (argon-gold) | implements the SOP | the SOP implemented in code | divergent (score 48) |

- **Argon Gold (argon-gold)** - missing: Model A is not implemented with its required short-side symmetry: the shared confirmation functions only recognize bullish sweeps, bullish pin bars, bullish engulfing, bullish double bottoms, and bullish MSB, so short setups cannot satisfy either confirmation model., The SOP's 1R breakeven move is not implemented; the code labels 1R as t1 but also emits a 2R target and never specifies or performs moving the stop to entry at 1R., The Model B requirement of a continuous M5 downtrend consisting of Lower High plus Lower Low is not explicitly verified before accepting the double bottom.; diverges: The trigger window changes the confirmation timing: for a qualifying bar up to six M5 bars old, the implementation enters at the current close rather than immediately on the confirming bar's close, contrary to the SOP., The confirmation models are evaluated from the latest M5 rows of the full frame rather than from data ending at each candidate trigger bar, so a candidate can be approved using confirmation candles that occurred after it., The stop-distance cap is checked against the trigger body's extreme (body_top/body_bot), not the actual reported entry/current close. After entry is reset to current_close, the risk can exceed $5 without being rechecked, for example when price has moved away from the trigger.
