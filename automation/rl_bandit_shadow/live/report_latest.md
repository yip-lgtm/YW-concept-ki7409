# RL bandit live shadow

- Generated: 2026-12-19T18:53:21.430581+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 105 | resolved: 80 | still open: 1 | blocked before paper: 24
- Active policy: hier_ts | bandit take rate: 0.5625

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 45 | -21.60 USD | -0.22 | 33.3% | 946.00 | 0.99 | 0.00% |
| take_all | 80 | 675.01 USD | +6.75 | 36.2% | 1,036.00 | 1.15 | 53.39% |
| crt_stair_only | 17 | -437.80 USD | -4.38 | 23.5% | 998.20 | 0.68 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| B1-3in1 | 12 | 7 | 649.00 | 450.40 | +6.49 |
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
| B1-3in1 | 12 | 7 | 649.00 |
| OCS-BTC-5m | 19 | 6 | 167.60 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 0 | 0 | 0.00 |

## Reconciliation against the live book

- Matched signals: 66
- Mismatched: 0

## Context features measured

- atr_pct: 91/105 (86.7%)
- dxy_dir: 103/105 (98.1%)
- htf_flow: 0/105 (0.0%)
- red_green: 0/105 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 0.00 USD left, day P/L -100.00, hold=False

