# RL bandit live shadow

- Generated: 2026-12-14T16:01:11.678992+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 10 | resolved: 6 | still open: 0 | blocked before paper: 4
- Active policy: hier_ts | bandit take rate: 0.6667

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 4 | 565.40 USD | +5.65 | 75.0% | 105.00 | 6.38 | 72.27% |
| take_all | 6 | 355.40 USD | +3.55 | 50.0% | 315.00 | 2.13 | 55.88% |
| crt_stair_only | 2 | 513.60 USD | +5.14 | 100.0% | 0.00 | inf | 100.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| H-Pattern | 1 | 0 | -105.00 | 0.00 | -1.05 |
| OCS-BTC-5m | 2 | 1 | -210.00 | -105.00 | -2.10 |
| Stair | 2 | 2 | 513.60 | 513.60 | +5.14 |
| Two-Yang | 1 | 1 | 156.80 | 156.80 | +1.57 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 0 | 0 | 0.00 |
| OCS-BTC-5m | 2 | 1 | -210.00 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 0 | 0 | 0.00 |

## Reconciliation against the live book

- Matched signals: 3
- Mismatched: 0

## Context features measured

- atr_pct: 10/10 (100.0%)
- dxy_dir: 8/10 (80.0%)
- htf_flow: 0/10 (0.0%)
- red_green: 0/10 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 100.00 USD left, day P/L 0.00, hold=False

