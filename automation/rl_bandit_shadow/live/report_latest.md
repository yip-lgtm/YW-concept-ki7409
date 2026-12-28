# RL bandit live shadow

- Generated: 2026-12-28T11:18:18.053234+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 336 | resolved: 202 | still open: 2 | blocked before paper: 132
- Active policy: hier_ts | bandit take rate: 0.5792

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 117 | -858.43 USD | -8.58 | 34.2% | 1,831.00 | 0.88 | 0.00% |
| take_all | 202 | 372.28 USD | +3.72 | 37.6% | 1,780.02 | 1.03 | 182.28% |
| crt_stair_only | 28 | -614.62 USD | -6.15 | 21.4% | 1,470.02 | 0.69 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| Argon-Gold | 1 | 0 | -105.00 | 0.00 | -1.05 |
| B1-3in1 | 15 | 10 | 734.00 | 535.40 | +7.34 |
| CRT | 6 | 1 | 70.00 | -105.00 | +0.70 |
| H-Pattern | 8 | 3 | 81.80 | 46.80 | +0.82 |
| OCS-BTC-5m | 61 | 34 | -127.00 | -412.80 | -1.27 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 22 | 13 | -684.62 | -1.42 | -6.85 |
| TTrades-L12 | 13 | 5 | -58.86 | -165.21 | -0.59 |
| TTrades-L13 | 22 | 12 | -449.24 | -998.20 | -4.49 |
| TTrades-L14 | 24 | 16 | -328.80 | -871.20 | -3.29 |
| Two-Yang | 29 | 22 | 1,083.20 | 956.40 | +10.83 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 15 | 10 | 734.00 |
| OCS-BTC-5m | 61 | 34 | -127.00 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 1 | 0 | -105.00 |

## Reconciliation against the live book

- Matched signals: 143
- Mismatched: 3
  - Two-Yang|M2K=F|2026-12-24T15:46:53.864201+00:00: exit_level T2 vs TIMEOUT, R 1.618 vs 0.574, pnl 161.80 vs 57.40
  - Stair|MNQ=F|2026-12-24T21:01:22.741286+00:00: exit_level T2 vs TIMEOUT, R 2.618 vs 1.782, pnl 261.80 vs 178.18
  - CRT|MNQ=F|2026-12-28T03:01:36.461846+00:00: exit_level SL vs T2, R 0.000 vs 3.000, pnl 0.00 vs 300.00

## Context features measured

- atr_pct: 277/336 (82.4%)
- dxy_dir: 334/336 (99.4%)
- htf_flow: 0/336 (0.0%)
- red_green: 0/336 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 0.00 USD left, day P/L -514.60, hold=False

