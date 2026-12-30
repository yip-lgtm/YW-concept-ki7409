# RL bandit live shadow

- Generated: 2026-12-30T15:13:15.549695+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 440 | resolved: 271 | still open: 10 | blocked before paper: 159
- Active policy: hier_ts | bandit take rate: 0.5867

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 159 | 782.18 USD | +7.82 | 37.1% | 1,831.00 | 1.09 | 126.96% |
| take_all | 271 | 3,072.12 USD | +30.72 | 39.9% | 1,780.02 | 1.22 | 40.90% |
| crt_stair_only | 48 | 856.18 USD | +8.56 | 31.2% | 1,470.02 | 1.29 | 92.11% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| Argon-Gold | 1 | 0 | -105.00 | 0.00 | -1.05 |
| B1-3in1 | 29 | 22 | 664.00 | 275.40 | +6.64 |
| CRT | 13 | 5 | 735.00 | -325.00 | +7.35 |
| H-Pattern | 8 | 3 | 81.80 | 46.80 | +0.82 |
| OCS-BTC-5m | 68 | 37 | 185.20 | 57.60 | +1.85 |
| RSI-Div | 2 | 1 | 313.60 | 156.80 | +3.14 |
| Stair | 35 | 21 | 121.18 | 605.78 | +1.21 |
| TTrades-L12 | 19 | 7 | 96.53 | -113.42 | +0.96 |
| TTrades-L13 | 25 | 14 | 21.01 | -684.58 | +0.21 |
| TTrades-L14 | 30 | 19 | -435.20 | -662.60 | -4.35 |
| Two-Yang | 41 | 30 | 1,394.00 | 1,425.40 | +13.94 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 29 | 22 | 664.00 |
| OCS-BTC-5m | 68 | 37 | 185.20 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 1 | 0 | -105.00 |

## Reconciliation against the live book

- Matched signals: 197
- Mismatched: 5
  - Two-Yang|M2K=F|2026-12-24T15:46:53.864201+00:00: exit_level T2 vs TIMEOUT, R 1.618 vs 0.574, pnl 161.80 vs 57.40
  - Stair|MNQ=F|2026-12-24T21:01:22.741286+00:00: exit_level T2 vs TIMEOUT, R 2.618 vs 1.782, pnl 261.80 vs 178.18
  - CRT|MNQ=F|2026-12-28T03:01:36.461846+00:00: exit_level SL vs T2, R 0.000 vs 3.000, pnl 0.00 vs 300.00
  - B1-3in1|GC=F|2026-12-29T00:49:05.741836+00:00: exit_level SL vs T2, R 0.000 vs 1.000, pnl 0.00 vs 100.00
  - B1-3in1|MGC=F|2026-12-29T00:49:05.741836+00:00: exit_level SL vs T2, R 0.000 vs 1.000, pnl 0.00 vs 100.00

## Context features measured

- atr_pct: 358/440 (81.4%)
- dxy_dir: 438/440 (99.5%)
- htf_flow: 0/440 (0.0%)
- red_green: 0/440 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 1,432.60 USD left, day P/L 1,332.60, hold=False

