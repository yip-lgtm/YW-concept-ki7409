# RL bandit live shadow

- Generated: 2026-12-15T13:29:15.755662+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 19 | resolved: 12 | still open: 1 | blocked before paper: 6
- Active policy: hier_ts | bandit take rate: 0.5833

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 7 | 250.40 USD | +2.50 | 42.9% | 315.00 | 1.60 | 163.18% |
| take_all | 12 | 249.00 USD | +2.49 | 41.7% | 315.00 | 1.34 | 79.76% |
| crt_stair_only | 4 | 303.60 USD | +3.04 | 50.0% | 210.00 | 2.45 | 169.17% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| H-Pattern | 1 | 0 | -105.00 | 0.00 | -1.05 |
| OCS-BTC-5m | 4 | 1 | -158.20 | -105.00 | -1.58 |
| Stair | 4 | 4 | 303.60 | 303.60 | +3.04 |
| TTrades-L12 | 1 | 1 | -105.00 | -105.00 | -1.05 |
| TTrades-L13 | 1 | 0 | 156.80 | 0.00 | +1.57 |
| Two-Yang | 1 | 1 | 156.80 | 156.80 | +1.57 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 0 | 0 | 0.00 |
| OCS-BTC-5m | 4 | 1 | -158.20 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 0 | 0 | 0.00 |

## Reconciliation against the live book

- Matched signals: 10
- Mismatched: 0

## Context features measured

- atr_pct: 17/19 (89.5%)
- dxy_dir: 17/19 (89.5%)
- htf_flow: 0/19 (0.0%)
- red_green: 0/19 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 0.00 USD left, day P/L -338.20, hold=True

