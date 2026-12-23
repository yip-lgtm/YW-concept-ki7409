# RL bandit live shadow

- Generated: 2026-12-23T21:44:52.007260+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 188 | resolved: 130 | still open: 10 | blocked before paper: 48
- Active policy: hier_ts | bandit take rate: 0.5846

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 76 | 295.20 USD | +2.95 | 34.2% | 1,831.00 | 1.07 | 298.10% |
| take_all | 130 | 2,049.43 USD | +20.49 | 39.2% | 1,036.00 | 1.32 | 42.94% |
| crt_stair_only | 18 | -542.80 USD | -5.43 | 22.2% | 1,103.20 | 0.63 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| B1-3in1 | 12 | 7 | 649.00 | 450.40 | +6.49 |
| CRT | 2 | 1 | -210.00 | -105.00 | -2.10 |
| H-Pattern | 3 | 1 | 46.80 | 156.80 | +0.47 |
| OCS-BTC-5m | 45 | 24 | 767.60 | 113.60 | +7.68 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 16 | 11 | -332.80 | -69.60 | -3.33 |
| TTrades-L12 | 6 | 3 | -106.40 | -315.00 | -1.06 |
| TTrades-L13 | 18 | 10 | -580.97 | -1,050.00 | -5.81 |
| TTrades-L14 | 10 | 5 | 259.00 | -263.20 | +2.59 |
| Two-Yang | 17 | 13 | 1,400.40 | 1,220.40 | +14.00 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 12 | 7 | 649.00 |
| OCS-BTC-5m | 45 | 24 | 767.60 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 0 | 0 | 0.00 |

## Reconciliation against the live book

- Matched signals: 96
- Mismatched: 0

## Context features measured

- atr_pct: 145/188 (77.1%)
- dxy_dir: 186/188 (98.9%)
- htf_flow: 0/188 (0.0%)
- red_green: 0/188 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 1,000.00 USD left, day P/L 900.00, hold=False

