# RL bandit live shadow

- Generated: 2026-12-25T07:39:36.732503+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 247 | resolved: 147 | still open: 16 | blocked before paper: 84
- Active policy: hier_ts | bandit take rate: 0.6054

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 89 | -246.20 USD | -2.46 | 32.6% | 1,831.00 | 0.95 | 0.00% |
| take_all | 147 | 1,318.03 USD | +13.18 | 37.4% | 1,036.00 | 1.17 | 51.49% |
| crt_stair_only | 18 | -542.80 USD | -5.43 | 22.2% | 1,103.20 | 0.63 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| Argon-Gold | 1 | 0 | -105.00 | 0.00 | -1.05 |
| B1-3in1 | 14 | 9 | 739.00 | 540.40 | +7.39 |
| CRT | 2 | 1 | -210.00 | -105.00 | -2.10 |
| H-Pattern | 5 | 2 | 66.80 | 51.80 | +0.67 |
| OCS-BTC-5m | 50 | 29 | 242.60 | -411.40 | +2.43 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 16 | 11 | -332.80 | -69.60 | -3.33 |
| TTrades-L12 | 6 | 3 | -106.40 | -315.00 | -1.06 |
| TTrades-L13 | 19 | 11 | -424.17 | -893.20 | -4.24 |
| TTrades-L14 | 10 | 5 | 259.00 | -263.20 | +2.59 |
| Two-Yang | 23 | 17 | 1,032.20 | 1,062.20 | +10.32 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 14 | 9 | 739.00 |
| OCS-BTC-5m | 50 | 29 | 242.60 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 1 | 0 | -105.00 |

## Reconciliation against the live book

- Matched signals: 112
- Mismatched: 0

## Context features measured

- atr_pct: 201/247 (81.4%)
- dxy_dir: 245/247 (99.2%)
- htf_flow: 0/247 (0.0%)
- red_green: 0/247 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 0.00 USD left, day P/L -208.20, hold=False

