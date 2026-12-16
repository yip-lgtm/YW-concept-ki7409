# Report audit - strategy fidelity

Whether each detector implements the SOP it is documented against.

**1 red** - 0 amber - 0 ok

red = the recomputed value disagrees with the reported value.
amber = a number with no data file to check it against.

## Red - does not add up

| Family | Subject | Check | Expected | Reported |
|---|---|---|---|---|
| strategy_fidelity | Argon Gold (argon-gold) | implements the SOP | the SOP implemented in code | divergent (score 38) |

- **Argon Gold (argon-gold)** - missing: Model A is not evaluated relative to the trigger bar; it always examines the final two bars of df_5m while the loop may be evaluating an older bar., Model B is not evaluated relative to the trigger bar; it always examines the final eight bars of df_5m while the loop may be evaluating an older bar., The required prior lower-high/lower-low downtrend and the stopping of that downtrend are not explicitly verified for Model B.; diverges: The code applies one fixed current 15M box and current 1H bias to bars from the prior six-bar window, although each trigger should be evaluated against the box and higher-timeframe context available at that time., The code's box break test uses the maximum body endpoint rather than the close: body_top > box_high or body_bot < box_low, whereas the SOP requires the M5 candle to close with its body beyond the box edge., The stop-distance cap is checked against the trigger bar's body edge, but the reported entry is replaced with the current close without reapplying the $5 cap; the post-replacement risk may exceed $5 while still returning present=True.
