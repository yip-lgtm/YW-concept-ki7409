# RL bandit live shadow

- Generated: 2026-12-19T13:38:50.081157+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 103 | resolved: 79 | still open: 0 | blocked before paper: 24
- Active policy: hier_ts | bandit take rate: 0.557

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 44 | 83.40 USD | +0.83 | 34.1% | 913.20 | 1.03 | 558.03% |
| take_all | 79 | 780.01 USD | +7.80 | 36.7% | 1,036.00 | 1.18 | 46.20% |
| crt_stair_only | 17 | -437.80 USD | -4.38 | 23.5% | 998.20 | 0.68 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| B1-3in1 | 11 | 6 | 754.00 | 555.40 | +7.54 |
| CRT | 2 | 1 | -210.00 | -105.00 | -2.10 |
| H-Pattern | 3 | 1 | 46.80 | 156.80 | +0.47 |
| OCS-BTC-5m | 19 | 6 | 167.60 | -106.40 | +1.68 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 15 | 11 | -227.80 | -69.60 | -2.28 |
| TTrades-L12 | 1 | 1 | -105.00 | -105.00 | -1.05 |
| TTrades-L13 | 13 | 7 | -317.79 | -735.00 | -3.18 |
| Two-Yang | 14 | 10 | 515.40 | 335.40 | +5.15 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 11 | 6 | 754.00 |
| OCS-BTC-5m | 19 | 6 | 167.60 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 0 | 0 | 0.00 |

## Reconciliation against the live book

- Matched signals: 65
- Mismatched: 0

## Context features measured

- atr_pct: 89/103 (86.4%)
- dxy_dir: 101/103 (98.1%)
- htf_flow: 0/103 (0.0%)
- red_green: 0/103 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 391.80 USD left, day P/L 291.80, hold=False

