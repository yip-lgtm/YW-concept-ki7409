# RL bandit live shadow

- Generated: 2026-12-26T22:19:00.831877+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 303 | resolved: 166 | still open: 16 | blocked before paper: 121
- Active policy: hier_ts | bandit take rate: 0.5964

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 99 | 15.70 USD | +0.16 | 36.4% | 1,831.00 | 1.00 | 3323.57% |
| take_all | 166 | 1,797.70 USD | +17.98 | 41.0% | 1,036.00 | 1.21 | 37.75% |
| crt_stair_only | 18 | -542.80 USD | -5.43 | 22.2% | 1,103.20 | 0.63 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| Argon-Gold | 1 | 0 | -105.00 | 0.00 | -1.05 |
| B1-3in1 | 14 | 9 | 739.00 | 540.40 | +7.39 |
| CRT | 2 | 1 | -210.00 | -105.00 | -2.10 |
| H-Pattern | 6 | 2 | 191.80 | 51.80 | +1.92 |
| OCS-BTC-5m | 57 | 33 | -230.60 | -569.60 | -2.31 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 16 | 11 | -332.80 | -69.60 | -3.33 |
| TTrades-L12 | 9 | 5 | 99.34 | -165.21 | +0.99 |
| TTrades-L13 | 20 | 11 | -354.35 | -893.20 | -3.54 |
| TTrades-L14 | 15 | 8 | 497.71 | -149.69 | +4.98 |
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

- Matched signals: 122
- Mismatched: 0

## Context features measured

- atr_pct: 247/303 (81.5%)
- dxy_dir: 301/303 (99.3%)
- htf_flow: 0/303 (0.0%)
- red_green: 0/303 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 161.80 USD left, day P/L 61.80, hold=False

