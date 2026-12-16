# RL bandit live shadow

- Generated: 2026-12-16T23:35:24.710396+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 35 | resolved: 27 | still open: 0 | blocked before paper: 8
- Active policy: hier_ts | bandit take rate: 0.6667

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 18 | 504.40 USD | +5.04 | 44.4% | 420.00 | 1.48 | 92.27% |
| take_all | 27 | 183.00 USD | +1.83 | 37.0% | 636.40 | 1.11 | 196.94% |
| crt_stair_only | 5 | 560.40 USD | +5.60 | 60.0% | 210.00 | 3.67 | 91.65% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| H-Pattern | 2 | 0 | -110.00 | 0.00 | -1.10 |
| OCS-BTC-5m | 7 | 3 | -211.40 | -53.20 | -2.11 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 5 | 5 | 560.40 | 560.40 | +5.60 |
| TTrades-L12 | 1 | 1 | -105.00 | -105.00 | -1.05 |
| TTrades-L13 | 4 | 2 | -158.20 | -210.00 | -1.58 |
| Two-Yang | 7 | 6 | 50.40 | 155.40 | +0.50 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 0 | 0 | 0.00 |
| OCS-BTC-5m | 7 | 3 | -211.40 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 0 | 0 | 0.00 |

## Reconciliation against the live book

- Matched signals: 22
- Mismatched: 0

## Context features measured

- atr_pct: 30/35 (85.7%)
- dxy_dir: 33/35 (94.3%)
- htf_flow: 0/35 (0.0%)
- red_green: 0/35 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 0.00 USD left, day P/L -338.20, hold=False

