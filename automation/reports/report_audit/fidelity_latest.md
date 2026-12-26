# Report audit - strategy fidelity

Whether each detector implements the SOP it is documented against.

**1 red** - 0 amber - 0 ok

red = the recomputed value disagrees with the reported value.
amber = a number with no data file to check it against.

## Red - does not add up

| Family | Subject | Check | Expected | Reported |
|---|---|---|---|---|
| strategy_fidelity | Argon Gold (argon-gold) | implements the SOP | the SOP implemented in code | divergent (score 52) |

- **Argon Gold (argon-gold)** - missing: Model B does not verify the required M5 downtrend sequence of consecutive Lower High + Lower Low, nor that the decline stopped before the double bottom., The specification permits entry after a M5 close breaking the box edge in either direction and also describes rolling a box for a short; the implementation only supports the standard box-break direction and does not implement the rolling-box short scenario., The $50 per-trade risk is defined but no position sizing or contract-count calculation is implemented.; diverges: The trigger window evaluates confirmation models against the latest M5 data rather than the structure ending at each candidate trigger bar, so an older breakout bar can be approved using later bars., The implementation uses the current close as the entry after a potentially stale trigger, contrary to entering immediately on the confirming bar's close or on a breakout of that bar., The stop-cap check is performed using the trigger-body edge before entry is repriced to the current close; the current-close risk is then recalculated without reapplying the $5 cap, so a reported signal can exceed the cap.
