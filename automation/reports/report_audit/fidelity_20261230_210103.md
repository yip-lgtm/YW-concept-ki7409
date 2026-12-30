# Report audit - strategy fidelity

Whether each detector implements the SOP it is documented against.

**1 red** - 0 amber - 0 ok

red = the recomputed value disagrees with the reported value.
amber = a number with no data file to check it against.

## Red - does not add up

| Family | Subject | Check | Expected | Reported |
|---|---|---|---|---|
| strategy_fidelity | Argon Gold (argon-gold) | implements the SOP | the SOP implemented in code | divergent (score 32) |

- **Argon Gold (argon-gold)** - missing: The confirmation models are not evaluated on the candidate trigger bar; Model A always inspects the final two rows of df_5m, and Model B always inspects its final eight rows, regardless of which bar in the six-bar scan window is being tested., The required 1R breakeven stop and 1.5R take-profit management flow is not implemented; the detector only emits targets and contains no position-management logic to move the stop to breakeven after 1R., The $50 per-trade risk rule is not used to calculate quantity or otherwise enforced.; diverges: The M5 body-break requirement is applied to the scanned bar, but the confirmation model is evaluated on unrelated final-window bars. A stale bar can therefore be paired with a newer bar's body breakout., The implementation enters at the current close even when the qualifying trigger occurred up to 30 minutes earlier, despite the stated 'immediate market entry' on confirmation and its own note that using the trigger close would be a historical fill., The stop-cap check is performed before the 0.01 buffer is added, so the final stop distance can exceed $5.00 when the preliminary distance is exactly $5.00.
