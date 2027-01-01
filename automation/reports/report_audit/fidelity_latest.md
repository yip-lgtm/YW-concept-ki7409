# Report audit - strategy fidelity

Whether each detector implements the SOP it is documented against.

**1 red** - 0 amber - 0 ok

red = the recomputed value disagrees with the reported value.
amber = a number with no data file to check it against.

## Red - does not add up

| Family | Subject | Check | Expected | Reported |
|---|---|---|---|---|
| strategy_fidelity | Argon Gold (argon-gold) | implements the SOP | the SOP implemented in code | divergent (score 48) |

- **Argon Gold (argon-gold)** - missing: Model A and Model B are evaluated against the end of the full M5 series rather than the candidate trigger bar, so an old confirmation can validate a later unrelated breakout bar., Model B does not verify the required M5 downtrend of consecutive Lower Highs and Lower Lows., Model B does not verify that the two lows are the two actual swing lows; it uses fixed negative offsets lows[-4] and lows[-3].; diverges: The detector scans up to six historical M5 bars but always sets entry to the current close, so it can report a breakout as actionable several bars after its confirmation and even after the original structure is no longer valid., The stop-distance cap is checked against the candidate bar's provisional entry, but the final reported signal can use the current close; only the newly calculated final risk is not rechecked against the $5 cap., A bullish engulfing alone can satisfy Model A through the same-bar branch, contrary to the required liquidity sweep before rejection.
