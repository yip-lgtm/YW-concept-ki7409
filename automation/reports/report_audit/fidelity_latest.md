# Report audit - strategy fidelity

Whether each detector implements the SOP it is documented against.

**1 red** - 0 amber - 0 ok

red = the recomputed value disagrees with the reported value.
amber = a number with no data file to check it against.

## Red - does not add up

| Family | Subject | Check | Expected | Reported |
|---|---|---|---|---|
| strategy_fidelity | Argon Gold (argon-gold) | implements the SOP | the SOP implemented in code | divergent (score 58) |

- **Argon Gold (argon-gold)** - missing: The $50 per-trade risk is defined but never used to size or validate the trade., Model B does not verify the preceding M5 downtrend as consecutive Lower High + Lower Low before accepting the double bottom., Model B does not require the two bottoms to be close in price; the 0.2% tolerance only checks that the second low is not materially below the first.; diverges: The implementation requires every signal to have an M5 body breakout of the 15M box before accepting either confirmation model, but the SOP's Models A and B describe confirmation after a pullback into value/support without requiring a box breakout., For shorts, Model A still detects a bullish-style sweep/rejection: it sweeps the box high and requires a reclaim plus pin bar or bullish engulfing, rather than the specified mirrored bearish sweep and rejection., The scan allows signals up to six M5 bars old and reports the current close as entry, whereas the SOP requires immediate market entry when the confirming candle closes; this permits delayed entries after the actual trigger.
