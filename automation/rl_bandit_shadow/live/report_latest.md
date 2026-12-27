# RL bandit live shadow

- Generated: 2026-12-27T19:43:51.419531+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 319 | resolved: 177 | still open: 15 | blocked before paper: 127
- Active policy: hier_ts | bandit take rate: 0.5932

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 105 | -138.41 USD | -1.38 | 36.2% | 1,831.00 | 0.98 | 0.00% |
| take_all | 177 | 1,857.30 USD | +18.57 | 41.2% | 1,036.00 | 1.21 | 36.54% |
| crt_stair_only | 19 | -547.80 USD | -5.48 | 21.1% | 1,108.20 | 0.63 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| Argon-Gold | 1 | 0 | -105.00 | 0.00 | -1.05 |
| B1-3in1 | 15 | 10 | 734.00 | 535.40 | +7.34 |
| CRT | 3 | 1 | -215.00 | -105.00 | -2.15 |
| H-Pattern | 7 | 3 | 186.80 | 46.80 | +1.87 |
| OCS-BTC-5m | 59 | 33 | -178.80 | -569.60 | -1.79 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 16 | 11 | -332.80 | -69.60 | -3.33 |
| TTrades-L12 | 10 | 5 | 256.14 | -165.21 | +2.56 |
| TTrades-L13 | 22 | 12 | -449.24 | -998.20 | -4.49 |
| TTrades-L14 | 16 | 9 | 511.20 | -136.20 | +5.11 |
| Two-Yang | 27 | 20 | 1,293.20 | 1,166.40 | +12.93 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 15 | 10 | 734.00 |
| OCS-BTC-5m | 59 | 33 | -178.80 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 1 | 0 | -105.00 |

## Reconciliation against the live book

- Matched signals: 128
- Mismatched: 0

## Context features measured

- atr_pct: 260/319 (81.5%)
- dxy_dir: 317/319 (99.4%)
- htf_flow: 0/319 (0.0%)
- red_green: 0/319 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 0.00 USD left, day P/L -200.00, hold=False

