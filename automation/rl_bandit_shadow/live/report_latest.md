# RL bandit live shadow

- Generated: 2026-12-29T08:18:14.126071+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 362 | resolved: 221 | still open: 4 | blocked before paper: 137
- Active policy: hier_ts | bandit take rate: 0.5792

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 128 | -204.43 USD | -2.04 | 35.9% | 1,831.00 | 0.97 | 0.00% |
| take_all | 221 | 1,148.08 USD | +11.48 | 38.5% | 1,780.02 | 1.10 | 59.11% |
| crt_stair_only | 34 | 78.98 USD | +0.79 | 26.5% | 1,470.02 | 1.04 | 650.29% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| Argon-Gold | 1 | 0 | -105.00 | 0.00 | -1.05 |
| B1-3in1 | 18 | 12 | 819.00 | 525.40 | +8.19 |
| CRT | 10 | 4 | 250.00 | -220.00 | +2.50 |
| H-Pattern | 8 | 3 | 81.80 | 46.80 | +0.82 |
| OCS-BTC-5m | 66 | 36 | -128.40 | -99.20 | -1.28 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 24 | 14 | -171.02 | 255.38 | -1.71 |
| TTrades-L12 | 13 | 5 | -58.86 | -165.21 | -0.59 |
| TTrades-L13 | 22 | 12 | -449.24 | -998.20 | -4.49 |
| TTrades-L14 | 26 | 16 | -538.80 | -871.20 | -5.39 |
| Two-Yang | 32 | 25 | 1,291.80 | 1,165.00 | +12.92 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 18 | 12 | 819.00 |
| OCS-BTC-5m | 66 | 36 | -128.40 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 1 | 0 | -105.00 |

## Reconciliation against the live book

- Matched signals: 160
- Mismatched: 5
  - Two-Yang|M2K=F|2026-12-24T15:46:53.864201+00:00: exit_level T2 vs TIMEOUT, R 1.618 vs 0.574, pnl 161.80 vs 57.40
  - Stair|MNQ=F|2026-12-24T21:01:22.741286+00:00: exit_level T2 vs TIMEOUT, R 2.618 vs 1.782, pnl 261.80 vs 178.18
  - CRT|MNQ=F|2026-12-28T03:01:36.461846+00:00: exit_level SL vs T2, R 0.000 vs 3.000, pnl 0.00 vs 300.00
  - B1-3in1|GC=F|2026-12-29T00:49:05.741836+00:00: exit_level SL vs T2, R 0.000 vs 1.000, pnl 0.00 vs 100.00
  - B1-3in1|MGC=F|2026-12-29T00:49:05.741836+00:00: exit_level SL vs T2, R 0.000 vs 1.000, pnl 0.00 vs 100.00

## Context features measured

- atr_pct: 298/362 (82.3%)
- dxy_dir: 360/362 (99.4%)
- htf_flow: 0/362 (0.0%)
- red_green: 0/362 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 447.20 USD left, day P/L 347.20, hold=False

