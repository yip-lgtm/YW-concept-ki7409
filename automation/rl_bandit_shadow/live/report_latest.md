# RL bandit live shadow

- Generated: 2026-12-27T14:54:00.776786+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 313 | resolved: 173 | still open: 16 | blocked before paper: 124
- Active policy: hier_ts | bandit take rate: 0.5954

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 103 | -85.81 USD | -0.86 | 35.9% | 1,831.00 | 0.99 | 0.00% |
| take_all | 173 | 2,004.79 USD | +20.05 | 41.0% | 1,036.00 | 1.24 | 33.85% |
| crt_stair_only | 19 | -547.80 USD | -5.48 | 21.1% | 1,108.20 | 0.63 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| Argon-Gold | 1 | 0 | -105.00 | 0.00 | -1.05 |
| B1-3in1 | 15 | 10 | 734.00 | 535.40 | +7.34 |
| CRT | 3 | 1 | -215.00 | -105.00 | -2.15 |
| H-Pattern | 7 | 3 | 186.80 | 46.80 | +1.87 |
| OCS-BTC-5m | 58 | 33 | -73.80 | -569.60 | -0.74 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 16 | 11 | -332.80 | -69.60 | -3.33 |
| TTrades-L12 | 10 | 5 | 256.14 | -165.21 | +2.56 |
| TTrades-L13 | 21 | 12 | -459.35 | -998.20 | -4.59 |
| TTrades-L14 | 16 | 9 | 511.20 | -136.20 | +5.11 |
| Two-Yang | 25 | 18 | 1,345.80 | 1,219.00 | +13.46 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 15 | 10 | 734.00 |
| OCS-BTC-5m | 58 | 33 | -73.80 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 1 | 0 | -105.00 |

## Reconciliation against the live book

- Matched signals: 126
- Mismatched: 0

## Context features measured

- atr_pct: 254/313 (81.2%)
- dxy_dir: 311/313 (99.4%)
- htf_flow: 0/313 (0.0%)
- red_green: 0/313 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 323.60 USD left, day P/L 223.60, hold=False

