# Report audit - strategy fidelity

Whether each detector implements the SOP it is documented against.

**0 red** - 1 amber - 0 ok

red = the recomputed value disagrees with the reported value.
amber = a number with no data file to check it against.

## Amber - cannot be verified

| Family | Subject | Check | Expected | Reported |
|---|---|---|---|---|
| strategy_fidelity | Argon Gold (argon-gold) | implements the SOP | the SOP implemented in code | partial (score 58) |

- **Argon Gold (argon-gold)** - missing: Model A does not require the sweep to occur at the prior secondary low or an explicit value-zone level; it only sweeps the box low., Model B does not verify the prerequisite M5 downtrend of consecutive Lower Highs and Lower Lows., Model B does not implement the specified second-low behavior of either holding the first low or making only a minor sweep before reclaiming.; diverges: The detector may return an old trigger from the six-bar window but enters at the current close, rather than entering at the confirming bar's close as documented; this changes the entry and stop distance from the actual signal., For shorts, Model A is implemented with the same bullish sweep/rejection primitives (`Low` sweep, close reclaim, bullish pin/engulfing) rather than the specified bearish mirror-image sweep and rejection model., The stop cap is checked against the trigger-bar body edge during evaluation, but the reported entry and risk are later replaced with the current close without reapplying the $5 cap, so an emitted signal can exceed the SOP stop limit.
