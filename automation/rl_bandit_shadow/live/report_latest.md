# RL bandit live shadow

- Generated: 2026-12-23T09:21:34.574135+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 168 | resolved: 125 | still open: 0 | blocked before paper: 43
- Active policy: hier_ts | bandit take rate: 0.568

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 71 | -579.80 USD | -5.80 | 32.4% | 1,831.00 | 0.87 | 0.00% |
| take_all | 125 | 1,174.43 USD | +11.74 | 38.4% | 1,036.00 | 1.18 | 57.78% |
| crt_stair_only | 18 | -542.80 USD | -5.43 | 22.2% | 1,103.20 | 0.63 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| B1-3in1 | 12 | 7 | 649.00 | 450.40 | +6.49 |
| CRT | 2 | 1 | -210.00 | -105.00 | -2.10 |
| H-Pattern | 3 | 1 | 46.80 | 156.80 | +0.47 |
| OCS-BTC-5m | 43 | 22 | 777.60 | 123.60 | +7.78 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 16 | 11 | -332.80 | -69.60 | -3.33 |
| TTrades-L12 | 6 | 3 | -106.40 | -315.00 | -1.06 |
| TTrades-L13 | 18 | 10 | -580.97 | -1,050.00 | -5.81 |
| TTrades-L14 | 10 | 5 | 259.00 | -263.20 | +2.59 |
| Two-Yang | 14 | 10 | 515.40 | 335.40 | +5.15 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 12 | 7 | 649.00 |
| OCS-BTC-5m | 43 | 22 | 777.60 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 0 | 0 | 0.00 |

## Reconciliation against the live book

- Matched signals: 91
- Mismatched: 0

## Context features measured

- atr_pct: 134/168 (79.8%)
- dxy_dir: 166/168 (98.8%)
- htf_flow: 0/168 (0.0%)
- red_green: 0/168 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 30.00 USD left, day P/L -70.00, hold=False

