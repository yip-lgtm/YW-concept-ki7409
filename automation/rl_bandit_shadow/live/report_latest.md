# RL bandit live shadow

- Generated: 2026-12-19T08:45:18.409113+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 102 | resolved: 78 | still open: 1 | blocked before paper: 23
- Active policy: hier_ts | bandit take rate: 0.5641

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 44 | 83.40 USD | +0.83 | 34.1% | 913.20 | 1.03 | 558.03% |
| take_all | 78 | 655.01 USD | +6.55 | 35.9% | 1,036.00 | 1.15 | 55.02% |
| crt_stair_only | 17 | -437.80 USD | -4.38 | 23.5% | 998.20 | 0.68 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| B1-3in1 | 11 | 6 | 754.00 | 555.40 | +7.54 |
| CRT | 2 | 1 | -210.00 | -105.00 | -2.10 |
| H-Pattern | 3 | 1 | 46.80 | 156.80 | +0.47 |
| OCS-BTC-5m | 18 | 6 | 42.60 | -106.40 | +0.43 |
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
| OCS-BTC-5m | 18 | 6 | 42.60 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 0 | 0 | 0.00 |

## Reconciliation against the live book

- Matched signals: 64
- Mismatched: 0

## Context features measured

- atr_pct: 88/102 (86.3%)
- dxy_dir: 100/102 (98.0%)
- htf_flow: 0/102 (0.0%)
- red_green: 0/102 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 261.80 USD left, day P/L 161.80, hold=False

