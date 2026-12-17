# Report audit - strategy fidelity

Whether each detector implements the SOP it is documented against.

**0 red** - 1 amber - 0 ok

red = the recomputed value disagrees with the reported value.
amber = a number with no data file to check it against.

## Amber - cannot be verified

| Family | Subject | Check | Expected | Reported |
|---|---|---|---|---|
| strategy_fidelity | Argon Gold (argon-gold) | implements the SOP | the SOP implemented in code | partial (score 48) |

- **Argon Gold (argon-gold)** - missing: Model A does not verify a preceding M5/M15 swing low or prior secondary low; it only sweeps the 15M box low., Model A does not require the sweep/rejection setup to be in the value zone or at the specified prior-low location., Model B does not establish a M5 downtrend consisting of consecutive Lower High and Lower Low before the double bottom.; diverges: The body-break test uses max(Open, Close) for longs and min(Open, Close) for shorts. This accepts a bar that opens outside the box but closes back inside it, rather than requiring a close-based body breakout as stated., The stop-cap check is performed against the trigger body's edge, not the eventual entry price/current close. After re-deriving risk from the current close, the code does not recheck the $5 cap., The code emits a 2.0R target as t3, although the SOP specifies 1.5R take profit.
