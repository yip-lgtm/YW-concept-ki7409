# RL bandit live shadow

- Generated: 2026-12-18T15:21:01.269883+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 98 | resolved: 76 | still open: 0 | blocked before paper: 22
- Active policy: hier_ts | bandit take rate: 0.5789

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 44 | 83.40 USD | +0.83 | 34.1% | 913.20 | 1.03 | 558.03% |
| take_all | 76 | 503.21 USD | +5.03 | 35.5% | 1,036.00 | 1.12 | 71.62% |
| crt_stair_only | 17 | -437.80 USD | -4.38 | 23.5% | 998.20 | 0.68 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| B1-3in1 | 11 | 6 | 754.00 | 555.40 | +7.54 |
| CRT | 2 | 1 | -210.00 | -105.00 | -2.10 |
| H-Pattern | 3 | 1 | 46.80 | 156.80 | +0.47 |
| OCS-BTC-5m | 16 | 6 | -109.20 | -106.40 | -1.09 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 15 | 11 | -227.80 | -69.60 | -2.28 |
| TTrades-L12 | 1 | 1 | -105.00 | -105.00 | -1.05 |
| TTrades-L13 | 13 | 7 | -317.79 | -735.00 | -3.18 |
| Two-Yang | 14 | 10 | 515.40 | 335.40 | +5.15 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 11 | 6 | 754.00 |
| OCS-BTC-5m | 16 | 6 | -109.20 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 0 | 0 | 0.00 |

## Reconciliation against the live book

- Matched signals: 62
- Mismatched: 0

## Context features measured

- atr_pct: 84/98 (85.7%)
- dxy_dir: 96/98 (98.0%)
- htf_flow: 0/98 (0.0%)
- red_green: 0/98 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 594.40 USD left, day P/L 494.40, hold=False

