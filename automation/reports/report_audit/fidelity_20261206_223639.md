# Report audit - strategy fidelity

Whether each detector implements the SOP it is documented against.

**1 red** - 0 amber - 0 ok

red = the recomputed value disagrees with the reported value.
amber = a number with no data file to check it against.

## Red - does not add up

| Family | Subject | Check | Expected | Reported |
|---|---|---|---|---|
| strategy_fidelity | Argon Gold (argon-gold) | implements the SOP | the SOP implemented in code | divergent (score 38) |

- **Argon Gold (argon-gold)** - missing: Model A is not linked to the specific M5 trigger bar: the helper always examines the final two 5-minute bars rather than the swept/rejection bar under evaluation., Model B is not linked to the specific M5 trigger bar: the helper always examines the final eight bars rather than the bars ending at the trigger under evaluation., The code does not implement the specified M5 downtrend of consecutive Lower Highs and Lower Lows before the double bottom for Model B.; diverges: The trigger-window loop can return a qualifying bar from up to six bars ago, but it still evaluates confirmation against the final two or final eight M5 bars. Thus the M5 body breakout may occur on an old bar while Model A or B is detected on a different, later bar., The reported entry is changed to the current close after evaluation, while the stop remains based on the old trigger's structure; this is not the specified immediate market entry on the confirming M5 close., The stop-distance cap is checked using the preliminary body edge in _evaluate_bar, but the final reported entry is the current close. The final current-close-to-stop distance is not checked against the $5 cap, so a signal can be emitted whose actual entry has a wider stop.
