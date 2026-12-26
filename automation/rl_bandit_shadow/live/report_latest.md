# RL bandit live shadow

- Generated: 2026-12-26T15:34:00.144947+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 293 | resolved: 154 | still open: 23 | blocked before paper: 116
- Active policy: hier_ts | bandit take rate: 0.5974

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 92 | -299.40 USD | -2.99 | 32.6% | 1,831.00 | 0.95 | 0.00% |
| take_all | 154 | 1,336.63 USD | +13.37 | 37.7% | 1,036.00 | 1.16 | 50.77% |
| crt_stair_only | 18 | -542.80 USD | -5.43 | 22.2% | 1,103.20 | 0.63 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| Argon-Gold | 1 | 0 | -105.00 | 0.00 | -1.05 |
| B1-3in1 | 14 | 9 | 739.00 | 540.40 | +7.39 |
| CRT | 2 | 1 | -210.00 | -105.00 | -2.10 |
| H-Pattern | 6 | 2 | 191.80 | 51.80 | +1.92 |
| OCS-BTC-5m | 54 | 31 | -177.40 | -621.40 | -1.77 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 16 | 11 | -332.80 | -69.60 | -3.33 |
| TTrades-L12 | 6 | 3 | -106.40 | -315.00 | -1.06 |
| TTrades-L13 | 19 | 11 | -424.17 | -893.20 | -4.24 |
| TTrades-L14 | 10 | 5 | 259.00 | -263.20 | +2.59 |
| Two-Yang | 25 | 18 | 1,345.80 | 1,219.00 | +13.46 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 14 | 9 | 739.00 |
| OCS-BTC-5m | 54 | 31 | -177.40 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 1 | 0 | -105.00 |

## Reconciliation against the live book

- Matched signals: 119
- Mismatched: 0

## Context features measured

- atr_pct: 240/293 (81.9%)
- dxy_dir: 291/293 (99.3%)
- htf_flow: 0/293 (0.0%)
- red_green: 0/293 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 353.60 USD left, day P/L 253.60, hold=False

