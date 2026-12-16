# RL bandit live shadow

- Generated: 2026-12-16T07:28:28.408994+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 23 | resolved: 16 | still open: 0 | blocked before paper: 7
- Active policy: hier_ts | bandit take rate: 0.6875

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 11 | 715.80 USD | +7.16 | 54.5% | 315.00 | 2.36 | 57.08% |
| take_all | 16 | 714.40 USD | +7.14 | 50.0% | 315.00 | 1.85 | 43.20% |
| crt_stair_only | 5 | 560.40 USD | +5.60 | 60.0% | 210.00 | 3.67 | 91.65% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| H-Pattern | 1 | 0 | -105.00 | 0.00 | -1.05 |
| OCS-BTC-5m | 5 | 2 | -1.40 | 51.80 | -0.01 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 5 | 5 | 560.40 | 560.40 | +5.60 |
| TTrades-L12 | 1 | 1 | -105.00 | -105.00 | -1.05 |
| TTrades-L13 | 2 | 1 | 51.80 | -105.00 | +0.52 |
| Two-Yang | 1 | 1 | 156.80 | 156.80 | +1.57 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 0 | 0 | 0.00 |
| OCS-BTC-5m | 5 | 2 | -1.40 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 0 | 0 | 0.00 |

## Reconciliation against the live book

- Matched signals: 13
- Mismatched: 0

## Context features measured

- atr_pct: 20/23 (87.0%)
- dxy_dir: 21/23 (91.3%)
- htf_flow: 0/23 (0.0%)
- red_green: 0/23 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 785.40 USD left, day P/L 685.40, hold=False

