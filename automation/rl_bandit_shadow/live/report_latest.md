# RL bandit live shadow

- Generated: 2026-12-22T08:19:41.816875+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 159 | resolved: 114 | still open: 2 | blocked before paper: 43
- Active policy: hier_ts | bandit take rate: 0.5614

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 64 | -504.80 USD | -5.05 | 32.8% | 1,831.00 | 0.87 | 0.00% |
| take_all | 114 | 1,407.61 USD | +14.08 | 39.5% | 1,036.00 | 1.24 | 39.68% |
| crt_stair_only | 17 | -437.80 USD | -4.38 | 23.5% | 998.20 | 0.68 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| B1-3in1 | 12 | 7 | 649.00 | 450.40 | +6.49 |
| CRT | 2 | 1 | -210.00 | -105.00 | -2.10 |
| H-Pattern | 3 | 1 | 46.80 | 156.80 | +0.47 |
| OCS-BTC-5m | 38 | 17 | 642.60 | -11.40 | +6.43 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 15 | 11 | -227.80 | -69.60 | -2.28 |
| TTrades-L12 | 6 | 3 | -106.40 | -315.00 | -1.06 |
| TTrades-L13 | 15 | 9 | -527.79 | -945.00 | -5.28 |
| TTrades-L14 | 8 | 4 | 469.00 | -158.20 | +4.69 |
| Two-Yang | 14 | 10 | 515.40 | 335.40 | +5.15 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 12 | 7 | 649.00 |
| OCS-BTC-5m | 38 | 17 | 642.60 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 0 | 0 | 0.00 |

## Reconciliation against the live book

- Matched signals: 85
- Mismatched: 0

## Context features measured

- atr_pct: 128/159 (80.5%)
- dxy_dir: 157/159 (98.7%)
- htf_flow: 0/159 (0.0%)
- red_green: 0/159 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 360.00 USD left, day P/L 260.00, hold=False

