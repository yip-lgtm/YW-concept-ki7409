# RL bandit live shadow

- Generated: 2026-12-27T22:59:24.572356+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 322 | resolved: 179 | still open: 14 | blocked before paper: 129
- Active policy: hier_ts | bandit take rate: 0.5922

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 106 | 18.39 USD | +0.18 | 36.8% | 1,831.00 | 1.00 | 2837.41% |
| take_all | 179 | 1,909.10 USD | +19.09 | 41.3% | 1,036.00 | 1.22 | 35.55% |
| crt_stair_only | 19 | -547.80 USD | -5.48 | 21.1% | 1,108.20 | 0.63 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| Argon-Gold | 1 | 0 | -105.00 | 0.00 | -1.05 |
| B1-3in1 | 15 | 10 | 734.00 | 535.40 | +7.34 |
| CRT | 3 | 1 | -215.00 | -105.00 | -2.15 |
| H-Pattern | 8 | 3 | 81.80 | 46.80 | +0.82 |
| OCS-BTC-5m | 60 | 34 | -22.00 | -412.80 | -0.22 |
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
| OCS-BTC-5m | 60 | 34 | -22.00 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 1 | 0 | -105.00 |

## Reconciliation against the live book

- Matched signals: 129
- Mismatched: 0

## Context features measured

- atr_pct: 263/322 (81.7%)
- dxy_dir: 320/322 (99.4%)
- htf_flow: 0/322 (0.0%)
- red_green: 0/322 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 0.00 USD left, day P/L -300.00, hold=False

