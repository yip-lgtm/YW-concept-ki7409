# RL bandit live shadow

- Generated: 2026-12-27T16:32:55.308790+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 316 | resolved: 176 | still open: 14 | blocked before paper: 126
- Active policy: hier_ts | bandit take rate: 0.5966

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 105 | -138.41 USD | -1.38 | 36.2% | 1,831.00 | 0.98 | 0.00% |
| take_all | 176 | 1,962.30 USD | +19.62 | 41.5% | 1,036.00 | 1.23 | 34.58% |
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
| TTrades-L13 | 22 | 12 | -449.24 | -998.20 | -4.49 |
| TTrades-L14 | 16 | 9 | 511.20 | -136.20 | +5.11 |
| Two-Yang | 27 | 20 | 1,293.20 | 1,166.40 | +12.93 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 15 | 10 | 734.00 |
| OCS-BTC-5m | 58 | 33 | -73.80 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 1 | 0 | -105.00 |

## Reconciliation against the live book

- Matched signals: 127
- Mismatched: 0

## Context features measured

- atr_pct: 257/316 (81.3%)
- dxy_dir: 314/316 (99.4%)
- htf_flow: 0/316 (0.0%)
- red_green: 0/316 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 0.00 USD left, day P/L -100.00, hold=False

