# RL bandit live shadow

- Generated: 2026-12-29T20:26:14.918858+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 403 | resolved: 246 | still open: 9 | blocked before paper: 148
- Active policy: hier_ts | bandit take rate: 0.5732

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 141 | -160.44 USD | -1.60 | 36.2% | 1,831.00 | 0.98 | 0.00% |
| take_all | 246 | 2,264.50 USD | +22.64 | 39.8% | 1,780.02 | 1.17 | 41.06% |
| crt_stair_only | 42 | 362.58 USD | +3.63 | 28.6% | 1,470.02 | 1.14 | 141.65% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| Argon-Gold | 1 | 0 | -105.00 | 0.00 | -1.05 |
| B1-3in1 | 21 | 15 | 504.00 | 210.40 | +5.04 |
| CRT | 11 | 4 | 545.00 | -220.00 | +5.45 |
| H-Pattern | 8 | 3 | 81.80 | 46.80 | +0.82 |
| OCS-BTC-5m | 67 | 36 | 28.40 | -99.20 | +0.28 |
| RSI-Div | 2 | 1 | 313.60 | 156.80 | +3.14 |
| Stair | 31 | 18 | -182.42 | 197.18 | -1.82 |
| TTrades-L12 | 19 | 7 | 96.53 | -113.42 | +0.96 |
| TTrades-L13 | 23 | 12 | -292.61 | -998.20 | -2.93 |
| TTrades-L14 | 28 | 18 | -487.00 | -819.40 | -4.87 |
| Two-Yang | 35 | 27 | 1,762.20 | 1,478.60 | +17.62 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 21 | 15 | 504.00 |
| OCS-BTC-5m | 67 | 36 | 28.40 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 1 | 0 | -105.00 |

## Reconciliation against the live book

- Matched signals: 176
- Mismatched: 5
  - Two-Yang|M2K=F|2026-12-24T15:46:53.864201+00:00: exit_level T2 vs TIMEOUT, R 1.618 vs 0.574, pnl 161.80 vs 57.40
  - Stair|MNQ=F|2026-12-24T21:01:22.741286+00:00: exit_level T2 vs TIMEOUT, R 2.618 vs 1.782, pnl 261.80 vs 178.18
  - CRT|MNQ=F|2026-12-28T03:01:36.461846+00:00: exit_level SL vs T2, R 0.000 vs 3.000, pnl 0.00 vs 300.00
  - B1-3in1|GC=F|2026-12-29T00:49:05.741836+00:00: exit_level SL vs T2, R 0.000 vs 1.000, pnl 0.00 vs 100.00
  - B1-3in1|MGC=F|2026-12-29T00:49:05.741836+00:00: exit_level SL vs T2, R 0.000 vs 1.000, pnl 0.00 vs 100.00

## Context features measured

- atr_pct: 329/403 (81.6%)
- dxy_dir: 401/403 (99.5%)
- htf_flow: 0/403 (0.0%)
- red_green: 0/403 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 585.40 USD left, day P/L 485.40, hold=False

