# Report audit - strategy fidelity

Whether each detector implements the SOP it is documented against.

**1 red** - 0 amber - 0 ok

red = the recomputed value disagrees with the reported value.
amber = a number with no data file to check it against.

## Red - does not add up

| Family | Subject | Check | Expected | Reported |
|---|---|---|---|---|
| strategy_fidelity | Argon Gold (argon-gold) | implements the SOP | the SOP implemented in code | divergent (score 35) |

- **Argon Gold (argon-gold)** - missing: Model A does not require the sweep/rejection sequence to occur at the candidate trigger bar: confirmation is always read from the final two M5 bars, even when an older bar in the six-bar window is being evaluated., Model B does not verify the required prior M5 downtrend of consecutive Lower High + Lower Low, and it does not use the actual prior Lower High; it uses the highest high between the two lows., Model A does not require price to pull back into the value zone or reach the M15 prior secondary low before the sweep; it only compares the sweep with the box low.; diverges: The detector reports an entry at the current close even when the qualifying trigger occurred up to six M5 bars earlier, contradicting the stated requirement to enter immediately after the confirming bar closes or on a breakout order from that bar., For long entries, `_evaluate_bar` treats body_top greater than box_high as a body breakout, even if the body did not close above the box high; the SOP requires an M5 close with the body breaking the box edge., The `$5.00` cap is enforced in `_evaluate_bar` using `abs(entry - sl_ref)` for the trigger bar, then the entry is replaced with the current close and the risk is recomputed without reapplying the cap.
