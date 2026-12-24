# Report audit - strategy fidelity

Whether each detector implements the SOP it is documented against.

**1 red** - 0 amber - 0 ok

red = the recomputed value disagrees with the reported value.
amber = a number with no data file to check it against.

## Red - does not add up

| Family | Subject | Check | Expected | Reported |
|---|---|---|---|---|
| strategy_fidelity | Argon Gold (argon-gold) | implements the SOP | the SOP implemented in code | divergent (score 48) |

- **Argon Gold (argon-gold)** - missing: Model A is not tied to the trigger bar and may accept a sweep/rejection that occurred before the M5 box-body breakout; the SOP requires the M5/M15 confirmation candle and entry flow to be coherent., Model B is not evaluated relative to the trigger bar or the preceding Lower High that must be broken; the implementation checks only the last bar of the entire M5 frame and can report a model whose MSB predates the box breakout., No explicit $50 per-trade risk sizing is implemented; the constant SPOT_RISK_USD=50 is unused.; diverges: The detector scans up to six historical M5 bars but assigns the entry to the current close rather than requiring the trigger candle itself to be the confirming/entry candle. This can turn an old breakout into a new entry and changes the 1R/1.5R distances., The stop-distance cap is checked using the trigger candle's body edge, but after selecting a historical trigger the implementation re-derives risk from the current close without rechecking that the current-close stop remains within $5.0., The implementation adds a 2.0R third target, which the SOP does not specify.
