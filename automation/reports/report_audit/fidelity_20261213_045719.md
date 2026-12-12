# Report audit - strategy fidelity

Whether each detector implements the SOP it is documented against.

**1 red** - 0 amber - 0 ok

red = the recomputed value disagrees with the reported value.
amber = a number with no data file to check it against.

## Red - does not add up

| Family | Subject | Check | Expected | Reported |
|---|---|---|---|---|
| strategy_fidelity | Argon Gold (argon-gold) | implements the SOP | the SOP implemented in code | divergent (score 42) |

- **Argon Gold (argon-gold)** - missing: Model B does not verify the required preceding M5 downtrend of consecutive Lower Highs and Lower Lows., Model B does not require the MSB to be the latest confirmation bar; it always uses the final M5 bar rather than the candidate trigger bar., The short-side versions of Model A liquidity-sweep/rejection and Model B double-bottom/MSB are not implemented; the bullish helpers are reused for shorts.; diverges: Model A requires the sweep to precede the rejection, but the code permits a single bar to sweep and close back above the level while also qualifying as the rejection candle., The Model A Pin Bar helper accepts a long upper wick as a valid bullish pin bar, contrary to the specified long-lower-wick rejection candle., Model A's bullish-engulfing condition requires the current bullish body to cover the prior bearish body, but it can be evaluated against a prior bar that is not necessarily the sweep bar.
