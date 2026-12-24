# RL bandit live shadow

- Generated: 2026-12-24T10:23:45.572544+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 196 | resolved: 134 | still open: 11 | blocked before paper: 51
- Active policy: hier_ts | bandit take rate: 0.597

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 80 | -124.80 USD | -1.25 | 32.5% | 1,831.00 | 0.97 | 0.00% |
| take_all | 134 | 1,629.43 USD | +16.29 | 38.1% | 1,036.00 | 1.24 | 41.65% |
| crt_stair_only | 18 | -542.80 USD | -5.43 | 22.2% | 1,103.20 | 0.63 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| B1-3in1 | 12 | 7 | 649.00 | 450.40 | +6.49 |
| CRT | 2 | 1 | -210.00 | -105.00 | -2.10 |
| H-Pattern | 3 | 1 | 46.80 | 156.80 | +0.47 |
| OCS-BTC-5m | 48 | 27 | 452.60 | -201.40 | +4.53 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 16 | 11 | -332.80 | -69.60 | -3.33 |
| TTrades-L12 | 6 | 3 | -106.40 | -315.00 | -1.06 |
| TTrades-L13 | 18 | 10 | -580.97 | -1,050.00 | -5.81 |
| TTrades-L14 | 10 | 5 | 259.00 | -263.20 | +2.59 |
| Two-Yang | 18 | 14 | 1,295.40 | 1,115.40 | +12.95 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 12 | 7 | 649.00 |
| OCS-BTC-5m | 48 | 27 | 452.60 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 0 | 0 | 0.00 |

## Reconciliation against the live book

- Matched signals: 100
- Mismatched: 0

## Context features measured

- atr_pct: 151/196 (77.0%)
- dxy_dir: 194/196 (99.0%)
- htf_flow: 0/196 (0.0%)
- red_green: 0/196 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 600.00 USD left, day P/L 500.00, hold=False

