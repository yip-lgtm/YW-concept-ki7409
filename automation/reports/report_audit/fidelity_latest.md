# Report audit - strategy fidelity

Whether each detector implements the SOP it is documented against.

**1 red** - 0 amber - 0 ok

red = the recomputed value disagrees with the reported value.
amber = a number with no data file to check it against.

## Red - does not add up

| Family | Subject | Check | Expected | Reported |
|---|---|---|---|---|
| strategy_fidelity | Argon Gold (argon-gold) | implements the SOP | the SOP implemented in code | divergent (score 42) |

- **Argon Gold (argon-gold)** - missing: Model A and Model B are not evaluated relative to the trigger bar: both helpers always inspect the final two or final eight 5-minute bars, so older trigger-window bars cannot use their own preceding sweep or structure., Model B does not verify the required M5 downtrend of consecutive Lower Highs and Lower Lows before the double bottom, nor require the second low to stop making a new low., The Model B MSB level is defined as the highest high between the two fixed positional lows rather than the prior significant Lower High in the downtrend.; diverges: The stop-cap test is applied using the trigger/body-break entry, but after accepting a signal the implementation replaces that entry with the current close and recomputes risk without reapplying the $5 cap; the accepted trade can therefore have a stop distance greater than $5., The final detector output includes a 2.0R target (`t3`) and uses `t2_close` for 1.5R, but the specified strategy has only the 1.5R take profit; no 2R exit is described., Model A's short-side implementation calls the bullish-only sweep/rejection helper against the box high, so it requires a low sweep and bullish rejection rather than the SOP's mirrored high sweep and bearish rejection.
