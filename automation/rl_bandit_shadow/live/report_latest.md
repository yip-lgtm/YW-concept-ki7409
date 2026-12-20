# RL bandit live shadow

- Generated: 2026-12-20T22:24:28.463238+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 138 | resolved: 94 | still open: 6 | blocked before paper: 38
- Active policy: hier_ts | bandit take rate: 0.5638

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 53 | -401.60 USD | -4.02 | 32.1% | 1,576.00 | 0.88 | 0.00% |
| take_all | 94 | 586.81 USD | +5.87 | 36.2% | 1,036.00 | 1.12 | 61.42% |
| crt_stair_only | 17 | -437.80 USD | -4.38 | 23.5% | 998.20 | 0.68 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| B1-3in1 | 12 | 7 | 649.00 | 450.40 | +6.49 |
| CRT | 2 | 1 | -210.00 | -105.00 | -2.10 |
| H-Pattern | 3 | 1 | 46.80 | 156.80 | +0.47 |
| OCS-BTC-5m | 30 | 12 | 132.60 | -276.40 | +1.33 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 15 | 11 | -227.80 | -69.60 | -2.28 |
| TTrades-L12 | 2 | 1 | 51.80 | -105.00 | +0.52 |
| TTrades-L13 | 15 | 9 | -527.79 | -945.00 | -5.28 |
| Two-Yang | 14 | 10 | 515.40 | 335.40 | +5.15 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 12 | 7 | 649.00 |
| OCS-BTC-5m | 30 | 12 | 132.60 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 0 | 0 | 0.00 |

## Reconciliation against the live book

- Matched signals: 77
- Mismatched: 0

## Context features measured

- atr_pct: 116/138 (84.1%)
- dxy_dir: 136/138 (98.6%)
- htf_flow: 0/138 (0.0%)
- red_green: 0/138 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 260.00 USD left, day P/L 160.00, hold=False

