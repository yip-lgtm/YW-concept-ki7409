# RL bandit live shadow

- Generated: 2026-12-17T12:48:25.092239+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 55 | resolved: 43 | still open: 0 | blocked before paper: 12
- Active policy: hier_ts | bandit take rate: 0.6512

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 28 | 116.20 USD | +1.16 | 35.7% | 808.20 | 1.07 | 400.52% |
| take_all | 43 | -111.60 USD | -1.12 | 32.6% | 931.00 | 0.96 | 0.00% |
| crt_stair_only | 11 | -69.60 USD | -0.70 | 27.3% | 630.00 | 0.92 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| B1-3in1 | 8 | 4 | 283.60 | 241.80 | +2.84 |
| CRT | 2 | 1 | -210.00 | -105.00 | -2.10 |
| H-Pattern | 2 | 0 | -110.00 | 0.00 | -1.10 |
| OCS-BTC-5m | 9 | 4 | -159.60 | -158.20 | -1.60 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 9 | 9 | 140.40 | 140.40 | +1.40 |
| TTrades-L12 | 1 | 1 | -105.00 | -105.00 | -1.05 |
| TTrades-L13 | 4 | 2 | -158.20 | -210.00 | -1.58 |
| Two-Yang | 7 | 6 | 50.40 | 155.40 | +0.50 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 8 | 4 | 283.60 |
| OCS-BTC-5m | 9 | 4 | -159.60 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 0 | 0 | 0.00 |

## Reconciliation against the live book

- Matched signals: 38
- Mismatched: 0

## Context features measured

- atr_pct: 50/55 (90.9%)
- dxy_dir: 53/55 (96.4%)
- htf_flow: 0/55 (0.0%)
- red_green: 0/55 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 0.00 USD left, day P/L -552.80, hold=False

