# RL bandit live shadow

- Generated: 2026-12-21T01:32:59.174602+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 145 | resolved: 99 | still open: 6 | blocked before paper: 40
- Active policy: hier_ts | bandit take rate: 0.5455

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 54 | -276.60 USD | -2.77 | 33.3% | 1,576.00 | 0.92 | 0.00% |
| take_all | 99 | 1,045.41 USD | +10.45 | 38.4% | 1,036.00 | 1.20 | 57.74% |
| crt_stair_only | 17 | -437.80 USD | -4.38 | 23.5% | 998.20 | 0.68 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| B1-3in1 | 12 | 7 | 649.00 | 450.40 | +6.49 |
| CRT | 2 | 1 | -210.00 | -105.00 | -2.10 |
| H-Pattern | 3 | 1 | 46.80 | 156.80 | +0.47 |
| OCS-BTC-5m | 32 | 13 | 382.60 | -151.40 | +3.83 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 15 | 11 | -227.80 | -69.60 | -2.28 |
| TTrades-L12 | 3 | 1 | -53.20 | -105.00 | -0.53 |
| TTrades-L13 | 15 | 9 | -527.79 | -945.00 | -5.28 |
| TTrades-L14 | 2 | 0 | 313.60 | 0.00 | +3.14 |
| Two-Yang | 14 | 10 | 515.40 | 335.40 | +5.15 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 12 | 7 | 649.00 |
| OCS-BTC-5m | 32 | 13 | 382.60 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 0 | 0 | 0.00 |

## Reconciliation against the live book

- Matched signals: 79
- Mismatched: 0

## Context features measured

- atr_pct: 119/145 (82.1%)
- dxy_dir: 143/145 (98.6%)
- htf_flow: 0/145 (0.0%)
- red_green: 0/145 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 520.00 USD left, day P/L 420.00, hold=False

