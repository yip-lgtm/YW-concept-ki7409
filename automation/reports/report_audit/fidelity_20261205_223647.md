# Report audit - strategy fidelity

Whether each detector implements the SOP it is documented against.

**1 red** - 0 amber - 0 ok

red = the recomputed value disagrees with the reported value.
amber = a number with no data file to check it against.

## Red - does not add up

| Family | Subject | Check | Expected | Reported |
|---|---|---|---|---|
| strategy_fidelity | Argon Gold (argon-gold) | implements the SOP | the SOP implemented in code | divergent (score 52) |

- **Argon Gold (argon-gold)** - missing: Model A's sweep may be a wick through the preceding M15 secondary low, not only the 15M box low., Model A may enter immediately after the rejection confirmation even when that candle does not body-break the 15M box high., Model B does not require the M5 MSB candle to body-break the 15M box high, even though the stated practical flow requires an M5 body breakout of the box.; diverges: The stop cap is checked against the trigger-candle body edge in `_evaluate_bar`, but the reported entry is changed to the current close and the risk is recomputed afterward without reapplying the $5 cap. A stale trigger can therefore produce a signal whose current-entry risk exceeds $5., The 15-minute box is always the same current completed-box range for all six scanned trigger bars, rather than the box established before each trigger, so historical triggers are evaluated against a later box., Model A is hardwired to bullish candles and the box low, even for short trades. `_model_a_sweep_rejection` tests a low sweep, close above the level, a bullish pin bar, and bullish engulfing; the required bearish inverse for shorts is absent.
