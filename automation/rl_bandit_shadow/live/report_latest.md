# RL bandit live shadow

- Generated: 2026-12-28T01:00:10.308680+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 327 | resolved: 183 | still open: 14 | blocked before paper: 130
- Active policy: hier_ts | bandit take rate: 0.5902

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 108 | 86.57 USD | +0.87 | 37.0% | 1,831.00 | 1.01 | 602.75% |
| take_all | 183 | 1,767.28 USD | +17.67 | 41.0% | 1,036.00 | 1.19 | 38.40% |
| crt_stair_only | 23 | -689.62 USD | -6.90 | 21.7% | 1,318.20 | 0.61 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| Argon-Gold | 1 | 0 | -105.00 | 0.00 | -1.05 |
| B1-3in1 | 15 | 10 | 734.00 | 535.40 | +7.34 |
| CRT | 3 | 1 | -215.00 | -105.00 | -2.15 |
| H-Pattern | 8 | 3 | 81.80 | 46.80 | +0.82 |
| OCS-BTC-5m | 60 | 34 | -22.00 | -412.80 | -0.22 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 20 | 13 | -474.62 | -1.42 | -4.75 |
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

- Matched signals: 134
- Mismatched: 2
  - Two-Yang|M2K=F|2026-12-24T15:46:53.864201+00:00: exit_level T2 vs TIMEOUT, R 1.618 vs 0.574, pnl 161.80 vs 57.40
  - Stair|MNQ=F|2026-12-24T21:01:22.741286+00:00: exit_level T2 vs TIMEOUT, R 2.618 vs 1.782, pnl 261.80 vs 178.18

## Context features measured

- atr_pct: 268/327 (82.0%)
- dxy_dir: 325/327 (99.4%)
- htf_flow: 0/327 (0.0%)
- red_green: 0/327 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 185.40 USD left, day P/L 85.40, hold=False

