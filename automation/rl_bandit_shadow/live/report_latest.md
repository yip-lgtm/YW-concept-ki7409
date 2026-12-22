# RL bandit live shadow

- Generated: 2026-12-22T11:36:10.908540+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 160 | resolved: 115 | still open: 2 | blocked before paper: 43
- Active policy: hier_ts | bandit take rate: 0.5652

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 65 | -379.80 USD | -3.80 | 33.8% | 1,831.00 | 0.91 | 0.00% |
| take_all | 115 | 1,532.61 USD | +15.33 | 40.0% | 1,036.00 | 1.26 | 44.60% |
| crt_stair_only | 17 | -437.80 USD | -4.38 | 23.5% | 998.20 | 0.68 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| B1-3in1 | 12 | 7 | 649.00 | 450.40 | +6.49 |
| CRT | 2 | 1 | -210.00 | -105.00 | -2.10 |
| H-Pattern | 3 | 1 | 46.80 | 156.80 | +0.47 |
| OCS-BTC-5m | 39 | 18 | 767.60 | 113.60 | +7.68 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 15 | 11 | -227.80 | -69.60 | -2.28 |
| TTrades-L12 | 6 | 3 | -106.40 | -315.00 | -1.06 |
| TTrades-L13 | 15 | 9 | -527.79 | -945.00 | -5.28 |
| TTrades-L14 | 8 | 4 | 469.00 | -158.20 | +4.69 |
| Two-Yang | 14 | 10 | 515.40 | 335.40 | +5.15 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 12 | 7 | 649.00 |
| OCS-BTC-5m | 39 | 18 | 767.60 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 0 | 0 | 0.00 |

## Reconciliation against the live book

- Matched signals: 86
- Mismatched: 0

## Context features measured

- atr_pct: 129/160 (80.6%)
- dxy_dir: 158/160 (98.8%)
- htf_flow: 0/160 (0.0%)
- red_green: 0/160 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 490.00 USD left, day P/L 390.00, hold=False

