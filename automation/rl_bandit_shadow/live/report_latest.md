# RL bandit live shadow

- Generated: 2026-12-17T09:00:47.385752+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 54 | resolved: 40 | still open: 2 | blocked before paper: 12
- Active policy: hier_ts | bandit take rate: 0.625

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 25 | 431.20 USD | +4.31 | 40.0% | 493.20 | 1.31 | 107.93% |
| take_all | 40 | 203.40 USD | +2.03 | 35.0% | 876.40 | 1.09 | 177.19% |
| crt_stair_only | 8 | 245.40 USD | +2.45 | 37.5% | 315.00 | 1.47 | 209.29% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| B1-3in1 | 8 | 4 | 283.60 | 241.80 | +2.84 |
| CRT | 2 | 1 | -210.00 | -105.00 | -2.10 |
| H-Pattern | 2 | 0 | -110.00 | 0.00 | -1.10 |
| OCS-BTC-5m | 9 | 4 | -159.60 | -158.20 | -1.60 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 6 | 6 | 455.40 | 455.40 | +4.55 |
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

- Matched signals: 35
- Mismatched: 0

## Context features measured

- atr_pct: 49/54 (90.7%)
- dxy_dir: 52/54 (96.3%)
- htf_flow: 0/54 (0.0%)
- red_green: 0/54 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 0.00 USD left, day P/L -252.80, hold=False

