# RL bandit live shadow

- Generated: 2026-12-28T10:34:01.436343+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 335 | resolved: 201 | still open: 3 | blocked before paper: 131
- Active policy: hier_ts | bandit take rate: 0.5771

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 116 | -753.43 USD | -7.53 | 34.5% | 1,831.00 | 0.89 | 0.00% |
| take_all | 201 | 477.28 USD | +4.77 | 37.8% | 1,780.02 | 1.04 | 142.18% |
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
| Two-Yang | 28 | 21 | 1,188.20 | 1,061.40 | +11.88 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 15 | 10 | 734.00 |
| OCS-BTC-5m | 61 | 34 | -127.00 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 1 | 0 | -105.00 |

## Reconciliation against the live book

- Matched signals: 142
- Mismatched: 3
  - Two-Yang|M2K=F|2026-12-24T15:46:53.864201+00:00: exit_level T2 vs TIMEOUT, R 1.618 vs 0.574, pnl 161.80 vs 57.40
  - Stair|MNQ=F|2026-12-24T21:01:22.741286+00:00: exit_level T2 vs TIMEOUT, R 2.618 vs 1.782, pnl 261.80 vs 178.18
  - CRT|MNQ=F|2026-12-28T03:01:36.461846+00:00: exit_level SL vs T2, R 0.000 vs 3.000, pnl 0.00 vs 300.00

## Context features measured

- atr_pct: 276/335 (82.4%)
- dxy_dir: 333/335 (99.4%)
- htf_flow: 0/335 (0.0%)
- red_green: 0/335 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 0.00 USD left, day P/L -414.60, hold=False

