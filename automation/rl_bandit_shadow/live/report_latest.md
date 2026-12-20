# RL bandit live shadow

- Generated: 2026-12-20T17:16:44.625898+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 128 | resolved: 92 | still open: 1 | blocked before paper: 35
- Active policy: hier_ts | bandit take rate: 0.5543

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 51 | -651.60 USD | -6.52 | 29.4% | 1,576.00 | 0.81 | 0.00% |
| take_all | 92 | 336.81 USD | +3.37 | 34.8% | 1,036.00 | 1.07 | 107.00% |
| crt_stair_only | 17 | -437.80 USD | -4.38 | 23.5% | 998.20 | 0.68 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| B1-3in1 | 12 | 7 | 649.00 | 450.40 | +6.49 |
| CRT | 2 | 1 | -210.00 | -105.00 | -2.10 |
| H-Pattern | 3 | 1 | 46.80 | 156.80 | +0.47 |
| OCS-BTC-5m | 28 | 10 | -117.40 | -526.40 | -1.17 |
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
| OCS-BTC-5m | 28 | 10 | -117.40 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 0 | 0 | 0.00 |

## Reconciliation against the live book

- Matched signals: 75
- Mismatched: 0

## Context features measured

- atr_pct: 110/128 (85.9%)
- dxy_dir: 126/128 (98.4%)
- htf_flow: 0/128 (0.0%)
- red_green: 0/128 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 0.00 USD left, day P/L -100.00, hold=False

