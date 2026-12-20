# RL bandit live shadow

- Generated: 2026-12-20T23:53:39.619801+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 142 | resolved: 97 | still open: 6 | blocked before paper: 39
- Active policy: hier_ts | bandit take rate: 0.5567

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 54 | -276.60 USD | -2.77 | 33.3% | 1,576.00 | 0.92 | 0.00% |
| take_all | 97 | 1,025.41 USD | +10.25 | 38.1% | 1,036.00 | 1.20 | 56.91% |
| crt_stair_only | 17 | -437.80 USD | -4.38 | 23.5% | 998.20 | 0.68 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| B1-3in1 | 12 | 7 | 649.00 | 450.40 | +6.49 |
| CRT | 2 | 1 | -210.00 | -105.00 | -2.10 |
| H-Pattern | 3 | 1 | 46.80 | 156.80 | +0.47 |
| OCS-BTC-5m | 31 | 13 | 257.60 | -151.40 | +2.58 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 15 | 11 | -227.80 | -69.60 | -2.28 |
| TTrades-L12 | 2 | 1 | 51.80 | -105.00 | +0.52 |
| TTrades-L13 | 15 | 9 | -527.79 | -945.00 | -5.28 |
| TTrades-L14 | 2 | 0 | 313.60 | 0.00 | +3.14 |
| Two-Yang | 14 | 10 | 515.40 | 335.40 | +5.15 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 12 | 7 | 649.00 |
| OCS-BTC-5m | 31 | 13 | 257.60 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 0 | 0 | 0.00 |

## Reconciliation against the live book

- Matched signals: 78
- Mismatched: 0

## Context features measured

- atr_pct: 117/142 (82.4%)
- dxy_dir: 140/142 (98.6%)
- htf_flow: 0/142 (0.0%)
- red_green: 0/142 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 390.00 USD left, day P/L 290.00, hold=False

