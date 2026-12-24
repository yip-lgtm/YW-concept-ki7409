# RL bandit live shadow

- Generated: 2026-12-24T15:03:48.365650+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 207 | resolved: 138 | still open: 12 | blocked before paper: 57
- Active policy: hier_ts | bandit take rate: 0.6014

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 83 | 22.00 USD | +0.22 | 33.7% | 1,831.00 | 1.00 | 2758.18% |
| take_all | 138 | 1,671.23 USD | +16.71 | 38.4% | 1,036.00 | 1.23 | 40.60% |
| crt_stair_only | 18 | -542.80 USD | -5.43 | 22.2% | 1,103.20 | 0.63 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| Argon-Gold | 1 | 0 | -105.00 | 0.00 | -1.05 |
| B1-3in1 | 13 | 8 | 744.00 | 545.40 | +7.44 |
| CRT | 2 | 1 | -210.00 | -105.00 | -2.10 |
| H-Pattern | 4 | 2 | -58.20 | 51.80 | -0.58 |
| OCS-BTC-5m | 48 | 27 | 452.60 | -201.40 | +4.53 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 16 | 11 | -332.80 | -69.60 | -3.33 |
| TTrades-L12 | 6 | 3 | -106.40 | -315.00 | -1.06 |
| TTrades-L13 | 19 | 11 | -424.17 | -893.20 | -4.24 |
| TTrades-L14 | 10 | 5 | 259.00 | -263.20 | +2.59 |
| Two-Yang | 18 | 14 | 1,295.40 | 1,115.40 | +12.95 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 13 | 8 | 744.00 |
| OCS-BTC-5m | 48 | 27 | 452.60 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 1 | 0 | -105.00 |

## Reconciliation against the live book

- Matched signals: 103
- Mismatched: 0

## Context features measured

- atr_pct: 162/207 (78.3%)
- dxy_dir: 205/207 (99.0%)
- htf_flow: 0/207 (0.0%)
- red_green: 0/207 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 500.00 USD left, day P/L 400.00, hold=False

