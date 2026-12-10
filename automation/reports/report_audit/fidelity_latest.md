# Report audit - strategy fidelity

Whether each detector implements the SOP it is documented against.

**0 red** - 1 amber - 0 ok

red = the recomputed value disagrees with the reported value.
amber = a number with no data file to check it against.

## Amber - cannot be verified

| Family | Subject | Check | Expected | Reported |
|---|---|---|---|---|
| strategy_fidelity | Argon Gold (argon-gold) | implements the SOP | the SOP implemented in code | partial (score 58) |

- **Argon Gold (argon-gold)** - missing: Model A is restricted to the latest two M5 bars and always sweeps the box low, rather than allowing the specified value-area or prior M15 secondary-low reference and a sweep/rejection sequence with a genuinely prior reference candle., Model B does not verify the required continuous Lower High plus Lower Low downtrend before the double bottom., Model B's MSB reference is the highest high between the two selected lows, rather than the explicitly preceding Lower High.; diverges: The trigger-window loop evaluates each historical candidate bar, but `_model_a_sweep_rejection` and `_model_b_double_bottom_msb` always inspect the final two or final eight M5 bars rather than the candidate bar's corresponding historical context., For long entries, the code accepts a bullish candle whose body merely closes above the box high; `body_top > box_high` can occur when the open is already above the box, rather than requiring the confirming M5 close/body to break the box as specified., The stop-distance cap is checked against the candidate breakout body edge before the entry is changed to the current close; the later current-close risk is recalculated but is never checked again against the $5 cap.
