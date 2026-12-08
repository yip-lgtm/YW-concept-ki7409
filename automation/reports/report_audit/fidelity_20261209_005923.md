# Report audit - strategy fidelity

Whether each detector implements the SOP it is documented against.

**1 red** - 0 amber - 0 ok

red = the recomputed value disagrees with the reported value.
amber = a number with no data file to check it against.

## Red - does not add up

| Family | Subject | Check | Expected | Reported |
|---|---|---|---|---|
| strategy_fidelity | Argon Gold (argon-gold) | implements the SOP | the SOP implemented in code | divergent (score 48) |

- **Argon Gold (argon-gold)** - missing: Model A's same-bar sweep/rejection is not implemented as specified: the code requires the sweep to pierce the box low and then checks rejection on the same bar, but does not implement the specified same-or-next-bar sequence with the sweep/rejection relationship clearly preserved., Model A's value-area or prior M15 secondary-low reference is reduced to the box low; the prior M15 secondary-low alternative is not separately detected., Model B does not explicitly require a continuous M5 downtrend with consecutive Lower High and Lower Low before the double bottom.; diverges: The detector scans the last six M5 bars and enters at the current close, rather than requiring the current/last M5 bar itself to be the confirming breakout bar. This permits stale confirmations up to 30 minutes old., The confirmation models are evaluated independently of the candidate trigger bar: `_model_a_sweep_rejection` and `_model_b_double_bottom_msb` always inspect the final two or final eight M5 bars, not the bar being tested in the six-bar trigger window. Thus an older body breakout can be accepted using a newer confirmation model, or a current model can be attached to an older breakout., Model B's double-bottom test is not structurally tied to the MSB trigger bar and does not verify that the double bottom occurred before the breakout. It simply takes fixed bars -4 and -3 as the two lows and uses the highest intervening high as the Lower High.
