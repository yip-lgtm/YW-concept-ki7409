# RL bandit live shadow

- Generated: 2026-12-27T02:36:40.120253+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 306 | resolved: 169 | still open: 15 | blocked before paper: 122
- Active policy: hier_ts | bandit take rate: 0.5976

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 101 | 24.19 USD | +0.24 | 36.6% | 1,831.00 | 1.00 | 2157.09% |
| take_all | 169 | 1,801.19 USD | +18.01 | 40.8% | 1,036.00 | 1.21 | 37.68% |
| crt_stair_only | 19 | -547.80 USD | -5.48 | 21.1% | 1,108.20 | 0.63 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| Argon-Gold | 1 | 0 | -105.00 | 0.00 | -1.05 |
| B1-3in1 | 14 | 9 | 739.00 | 540.40 | +7.39 |
| CRT | 3 | 1 | -215.00 | -105.00 | -2.15 |
| H-Pattern | 7 | 3 | 186.80 | 46.80 | +1.87 |
| OCS-BTC-5m | 57 | 33 | -230.60 | -569.60 | -2.31 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 16 | 11 | -332.80 | -69.60 | -3.33 |
| TTrades-L12 | 9 | 5 | 99.34 | -165.21 | +0.99 |
| TTrades-L13 | 20 | 11 | -354.35 | -893.20 | -3.54 |
| TTrades-L14 | 16 | 9 | 511.20 | -136.20 | +5.11 |
| Two-Yang | 25 | 18 | 1,345.80 | 1,219.00 | +13.46 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 14 | 9 | 739.00 |
| OCS-BTC-5m | 57 | 33 | -230.60 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 1 | 0 | -105.00 |

## Reconciliation against the live book

- Matched signals: 124
- Mismatched: 0

## Context features measured

- atr_pct: 250/306 (81.7%)
- dxy_dir: 304/306 (99.3%)
- htf_flow: 0/306 (0.0%)
- red_green: 0/306 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 161.80 USD left, day P/L 61.80, hold=False

