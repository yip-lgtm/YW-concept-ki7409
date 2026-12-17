# RL bandit live shadow

- Generated: 2026-12-17T14:46:59.096166+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 61 | resolved: 45 | still open: 4 | blocked before paper: 12
- Active policy: hier_ts | bandit take rate: 0.6667

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 30 | 168.00 USD | +1.68 | 36.7% | 913.20 | 1.09 | 277.02% |
| take_all | 45 | -59.80 USD | -0.60 | 33.3% | 1,036.00 | 0.98 | 0.00% |
| crt_stair_only | 11 | -69.60 USD | -0.70 | 27.3% | 630.00 | 0.92 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| B1-3in1 | 8 | 4 | 283.60 | 241.80 | +2.84 |
| CRT | 2 | 1 | -210.00 | -105.00 | -2.10 |
| H-Pattern | 2 | 0 | -110.00 | 0.00 | -1.10 |
| OCS-BTC-5m | 10 | 5 | -2.80 | -1.40 | -0.03 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 9 | 9 | 140.40 | 140.40 | +1.40 |
| TTrades-L12 | 1 | 1 | -105.00 | -105.00 | -1.05 |
| TTrades-L13 | 5 | 3 | -263.20 | -315.00 | -2.63 |
| Two-Yang | 7 | 6 | 50.40 | 155.40 | +0.50 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 8 | 4 | 283.60 |
| OCS-BTC-5m | 10 | 5 | -2.80 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 0 | 0 | 0.00 |

## Reconciliation against the live book

- Matched signals: 39
- Mismatched: 0

## Context features measured

- atr_pct: 55/61 (90.2%)
- dxy_dir: 59/61 (96.7%)
- htf_flow: 0/61 (0.0%)
- red_green: 0/61 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 0.00 USD left, day P/L -391.00, hold=False

