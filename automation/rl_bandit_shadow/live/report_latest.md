# RL bandit live shadow

- Generated: 2026-12-20T07:58:46.113220+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 122 | resolved: 88 | still open: 2 | blocked before paper: 32
- Active policy: hier_ts | bandit take rate: 0.5455

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 48 | -336.60 USD | -3.37 | 31.2% | 1,261.00 | 0.89 | 0.00% |
| take_all | 88 | 495.01 USD | +4.95 | 35.2% | 1,036.00 | 1.10 | 72.81% |
| crt_stair_only | 17 | -437.80 USD | -4.38 | 23.5% | 998.20 | 0.68 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| B1-3in1 | 12 | 7 | 649.00 | 450.40 | +6.49 |
| CRT | 2 | 1 | -210.00 | -105.00 | -2.10 |
| H-Pattern | 3 | 1 | 46.80 | 156.80 | +0.47 |
| OCS-BTC-5m | 25 | 7 | 197.60 | -211.40 | +1.98 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 15 | 11 | -227.80 | -69.60 | -2.28 |
| TTrades-L12 | 1 | 1 | -105.00 | -105.00 | -1.05 |
| TTrades-L13 | 15 | 9 | -527.79 | -945.00 | -5.28 |
| Two-Yang | 14 | 10 | 515.40 | 335.40 | +5.15 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 12 | 7 | 649.00 |
| OCS-BTC-5m | 25 | 7 | 197.60 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 0 | 0 | 0.00 |

## Reconciliation against the live book

- Matched signals: 72
- Mismatched: 0

## Context features measured

- atr_pct: 104/122 (85.2%)
- dxy_dir: 120/122 (98.4%)
- htf_flow: 0/122 (0.0%)
- red_green: 0/122 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 60.00 USD left, day P/L -40.00, hold=False

