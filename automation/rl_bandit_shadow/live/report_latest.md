# RL bandit live shadow

- Generated: 2026-12-26T19:34:12.081936+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 299 | resolved: 158 | still open: 22 | blocked before paper: 119
- Active policy: hier_ts | bandit take rate: 0.5949

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 94 | -295.56 USD | -2.96 | 33.0% | 1,831.00 | 0.95 | 0.00% |
| take_all | 158 | 1,344.31 USD | +13.44 | 38.0% | 1,036.00 | 1.16 | 50.48% |
| crt_stair_only | 18 | -542.80 USD | -5.43 | 22.2% | 1,103.20 | 0.63 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| Argon-Gold | 1 | 0 | -105.00 | 0.00 | -1.05 |
| B1-3in1 | 14 | 9 | 739.00 | 540.40 | +7.39 |
| CRT | 2 | 1 | -210.00 | -105.00 | -2.10 |
| H-Pattern | 6 | 2 | 191.80 | 51.80 | +1.92 |
| OCS-BTC-5m | 56 | 32 | -387.40 | -726.40 | -3.87 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 16 | 11 | -332.80 | -69.60 | -3.33 |
| TTrades-L12 | 7 | 4 | 2.44 | -206.16 | +0.02 |
| TTrades-L13 | 19 | 11 | -424.17 | -893.20 | -4.24 |
| TTrades-L14 | 11 | 5 | 367.84 | -263.20 | +3.68 |
| Two-Yang | 25 | 18 | 1,345.80 | 1,219.00 | +13.46 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 14 | 9 | 739.00 |
| OCS-BTC-5m | 56 | 32 | -387.40 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 1 | 0 | -105.00 |

## Reconciliation against the live book

- Matched signals: 121
- Mismatched: 0

## Context features measured

- atr_pct: 244/299 (81.6%)
- dxy_dir: 297/299 (99.3%)
- htf_flow: 0/299 (0.0%)
- red_green: 0/299 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 0.00 USD left, day P/L -100.00, hold=False

