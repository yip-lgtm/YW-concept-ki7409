# RL bandit live shadow

- Generated: 2026-12-24T18:46:47.410203+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 223 | resolved: 143 | still open: 13 | blocked before paper: 67
- Active policy: hier_ts | bandit take rate: 0.6084

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 87 | -36.20 USD | -0.36 | 33.3% | 1,831.00 | 0.99 | 0.00% |
| take_all | 143 | 1,508.03 USD | +15.08 | 37.8% | 1,036.00 | 1.20 | 45.00% |
| crt_stair_only | 18 | -542.80 USD | -5.43 | 22.2% | 1,103.20 | 0.63 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| Argon-Gold | 1 | 0 | -105.00 | 0.00 | -1.05 |
| B1-3in1 | 14 | 9 | 739.00 | 540.40 | +7.39 |
| CRT | 2 | 1 | -210.00 | -105.00 | -2.10 |
| H-Pattern | 4 | 2 | -58.20 | 51.80 | -0.58 |
| OCS-BTC-5m | 49 | 28 | 347.60 | -306.40 | +3.48 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 16 | 11 | -332.80 | -69.60 | -3.33 |
| TTrades-L12 | 6 | 3 | -106.40 | -315.00 | -1.06 |
| TTrades-L13 | 19 | 11 | -424.17 | -893.20 | -4.24 |
| TTrades-L14 | 10 | 5 | 259.00 | -263.20 | +2.59 |
| Two-Yang | 21 | 16 | 1,242.20 | 1,167.20 | +12.42 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 14 | 9 | 739.00 |
| OCS-BTC-5m | 49 | 28 | 347.60 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 1 | 0 | -105.00 |

## Reconciliation against the live book

- Matched signals: 108
- Mismatched: 0

## Context features measured

- atr_pct: 177/223 (79.4%)
- dxy_dir: 221/223 (99.1%)
- htf_flow: 0/223 (0.0%)
- red_green: 0/223 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 61.80 USD left, day P/L -38.20, hold=False

