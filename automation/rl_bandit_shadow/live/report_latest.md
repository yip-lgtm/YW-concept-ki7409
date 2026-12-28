# RL bandit live shadow

- Generated: 2026-12-28T03:04:19.364099+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 331 | resolved: 197 | still open: 3 | blocked before paper: 131
- Active policy: hier_ts | bandit take rate: 0.5888

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 116 | -753.43 USD | -7.53 | 34.5% | 1,831.00 | 0.89 | 0.00% |
| take_all | 197 | 297.28 USD | +2.97 | 38.1% | 1,770.02 | 1.03 | 228.27% |
| crt_stair_only | 25 | -899.62 USD | -9.00 | 20.0% | 1,460.02 | 0.55 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| Argon-Gold | 1 | 0 | -105.00 | 0.00 | -1.05 |
| B1-3in1 | 15 | 10 | 734.00 | 535.40 | +7.34 |
| CRT | 3 | 1 | -215.00 | -105.00 | -2.15 |
| H-Pattern | 8 | 3 | 81.80 | 46.80 | +0.82 |
| OCS-BTC-5m | 60 | 34 | -22.00 | -412.80 | -0.22 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 22 | 13 | -684.62 | -1.42 | -6.85 |
| TTrades-L12 | 13 | 5 | -58.86 | -165.21 | -0.59 |
| TTrades-L13 | 22 | 12 | -449.24 | -998.20 | -4.49 |
| TTrades-L14 | 24 | 16 | -328.80 | -871.20 | -3.29 |
| Two-Yang | 28 | 21 | 1,188.20 | 1,061.40 | +11.88 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 15 | 10 | 734.00 |
| OCS-BTC-5m | 60 | 34 | -22.00 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 1 | 0 | -105.00 |

## Reconciliation against the live book

- Matched signals: 138
- Mismatched: 2
  - Two-Yang|M2K=F|2026-12-24T15:46:53.864201+00:00: exit_level T2 vs TIMEOUT, R 1.618 vs 0.574, pnl 161.80 vs 57.40
  - Stair|MNQ=F|2026-12-24T21:01:22.741286+00:00: exit_level T2 vs TIMEOUT, R 2.618 vs 1.782, pnl 261.80 vs 178.18

## Context features measured

- atr_pct: 272/331 (82.2%)
- dxy_dir: 329/331 (99.4%)
- htf_flow: 0/331 (0.0%)
- red_green: 0/331 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 0.00 USD left, day P/L -314.60, hold=False

