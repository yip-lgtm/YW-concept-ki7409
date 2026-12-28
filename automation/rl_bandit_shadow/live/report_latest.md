# RL bandit live shadow

- Generated: 2026-12-28T18:43:20.297083+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 342 | resolved: 207 | still open: 2 | blocked before paper: 133
- Active policy: hier_ts | bandit take rate: 0.5797

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 120 | -288.03 USD | -2.88 | 35.8% | 1,831.00 | 0.96 | 0.00% |
| take_all | 207 | 1,094.48 USD | +10.95 | 38.6% | 1,780.02 | 1.10 | 62.00% |
| crt_stair_only | 30 | -101.02 USD | -1.01 | 26.7% | 1,470.02 | 0.95 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| Argon-Gold | 1 | 0 | -105.00 | 0.00 | -1.05 |
| B1-3in1 | 15 | 10 | 734.00 | 535.40 | +7.34 |
| CRT | 6 | 1 | 70.00 | -105.00 | +0.70 |
| H-Pattern | 8 | 3 | 81.80 | 46.80 | +0.82 |
| OCS-BTC-5m | 62 | 34 | -232.00 | -412.80 | -2.32 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 24 | 14 | -171.02 | 255.38 | -1.71 |
| TTrades-L12 | 13 | 5 | -58.86 | -165.21 | -0.59 |
| TTrades-L13 | 22 | 12 | -449.24 | -998.20 | -4.49 |
| TTrades-L14 | 24 | 16 | -328.80 | -871.20 | -3.29 |
| Two-Yang | 31 | 24 | 1,396.80 | 1,270.00 | +13.97 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 15 | 10 | 734.00 |
| OCS-BTC-5m | 62 | 34 | -232.00 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 1 | 0 | -105.00 |

## Reconciliation against the live book

- Matched signals: 148
- Mismatched: 3
  - Two-Yang|M2K=F|2026-12-24T15:46:53.864201+00:00: exit_level T2 vs TIMEOUT, R 1.618 vs 0.574, pnl 161.80 vs 57.40
  - Stair|MNQ=F|2026-12-24T21:01:22.741286+00:00: exit_level T2 vs TIMEOUT, R 2.618 vs 1.782, pnl 261.80 vs 178.18
  - CRT|MNQ=F|2026-12-28T03:01:36.461846+00:00: exit_level SL vs T2, R 0.000 vs 3.000, pnl 0.00 vs 300.00

## Context features measured

- atr_pct: 282/342 (82.5%)
- dxy_dir: 340/342 (99.4%)
- htf_flow: 0/342 (0.0%)
- red_green: 0/342 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 323.60 USD left, day P/L 223.60, hold=False

