# RL bandit live shadow

- Generated: 2026-12-21T03:33:39.829682+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 150 | resolved: 101 | still open: 8 | blocked before paper: 41
- Active policy: hier_ts | bandit take rate: 0.5545

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 56 | -486.60 USD | -4.87 | 32.1% | 1,576.00 | 0.86 | 0.00% |
| take_all | 101 | 835.41 USD | +8.35 | 37.6% | 1,036.00 | 1.15 | 47.11% |
| crt_stair_only | 17 | -437.80 USD | -4.38 | 23.5% | 998.20 | 0.68 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| B1-3in1 | 12 | 7 | 649.00 | 450.40 | +6.49 |
| CRT | 2 | 1 | -210.00 | -105.00 | -2.10 |
| H-Pattern | 3 | 1 | 46.80 | 156.80 | +0.47 |
| OCS-BTC-5m | 33 | 14 | 277.60 | -256.40 | +2.78 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 15 | 11 | -227.80 | -69.60 | -2.28 |
| TTrades-L12 | 4 | 2 | -158.20 | -210.00 | -1.58 |
| TTrades-L13 | 15 | 9 | -527.79 | -945.00 | -5.28 |
| TTrades-L14 | 2 | 0 | 313.60 | 0.00 | +3.14 |
| Two-Yang | 14 | 10 | 515.40 | 335.40 | +5.15 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 12 | 7 | 649.00 |
| OCS-BTC-5m | 33 | 14 | 277.60 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 0 | 0 | 0.00 |

## Reconciliation against the live book

- Matched signals: 80
- Mismatched: 0

## Context features measured

- atr_pct: 122/150 (81.3%)
- dxy_dir: 148/150 (98.7%)
- htf_flow: 0/150 (0.0%)
- red_green: 0/150 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 420.00 USD left, day P/L 320.00, hold=False

