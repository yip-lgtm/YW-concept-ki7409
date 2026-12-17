# RL bandit live shadow

- Generated: 2026-12-17T18:59:29.111569+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 71 | resolved: 55 | still open: 1 | blocked before paper: 15
- Active policy: hier_ts | bandit take rate: 0.6364

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 35 | 504.80 USD | +5.05 | 37.1% | 913.20 | 1.26 | 92.19% |
| take_all | 55 | 775.61 USD | +7.76 | 36.4% | 1,036.00 | 1.27 | 46.47% |
| crt_stair_only | 13 | -279.60 USD | -2.80 | 23.1% | 840.00 | 0.73 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| B1-3in1 | 8 | 4 | 283.60 | 241.80 | +2.84 |
| CRT | 2 | 1 | -210.00 | -105.00 | -2.10 |
| H-Pattern | 3 | 1 | 46.80 | 156.80 | +0.47 |
| OCS-BTC-5m | 10 | 5 | -2.80 | -1.40 | -0.03 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 11 | 10 | -69.60 | 35.40 | -0.70 |
| TTrades-L12 | 1 | 1 | -105.00 | -105.00 | -1.05 |
| TTrades-L13 | 7 | 3 | 50.41 | -315.00 | +0.50 |
| Two-Yang | 12 | 9 | 625.40 | 440.40 | +6.25 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 8 | 4 | 283.60 |
| OCS-BTC-5m | 10 | 5 | -2.80 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 0 | 0 | 0.00 |

## Reconciliation against the live book

- Matched signals: 45
- Mismatched: 0

## Context features measured

- atr_pct: 62/71 (87.3%)
- dxy_dir: 69/71 (97.2%)
- htf_flow: 0/71 (0.0%)
- red_green: 0/71 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 261.80 USD left, day P/L 161.80, hold=False

