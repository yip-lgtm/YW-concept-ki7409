# RL bandit live shadow

- Generated: 2026-12-29T10:00:18.867508+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 367 | resolved: 225 | still open: 4 | blocked before paper: 138
- Active policy: hier_ts | bandit take rate: 0.5778

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 130 | -152.64 USD | -1.53 | 36.2% | 1,831.00 | 0.98 | 0.00% |
| take_all | 225 | 1,513.47 USD | +15.13 | 39.1% | 1,780.02 | 1.13 | 44.84% |
| crt_stair_only | 35 | -26.02 USD | -0.26 | 25.7% | 1,470.02 | 0.99 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| Argon-Gold | 1 | 0 | -105.00 | 0.00 | -1.05 |
| B1-3in1 | 18 | 12 | 819.00 | 525.40 | +8.19 |
| CRT | 10 | 4 | 250.00 | -220.00 | +2.50 |
| H-Pattern | 8 | 3 | 81.80 | 46.80 | +0.82 |
| OCS-BTC-5m | 66 | 36 | -128.40 | -99.20 | -1.28 |
| RSI-Div | 2 | 1 | 313.60 | 156.80 | +3.14 |
| Stair | 25 | 15 | -276.02 | 150.38 | -2.76 |
| TTrades-L12 | 15 | 6 | 254.73 | -8.42 | +2.55 |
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

- Matched signals: 161
- Mismatched: 5
  - Two-Yang|M2K=F|2026-12-24T15:46:53.864201+00:00: exit_level T2 vs TIMEOUT, R 1.618 vs 0.574, pnl 161.80 vs 57.40
  - Stair|MNQ=F|2026-12-24T21:01:22.741286+00:00: exit_level T2 vs TIMEOUT, R 2.618 vs 1.782, pnl 261.80 vs 178.18
  - CRT|MNQ=F|2026-12-28T03:01:36.461846+00:00: exit_level SL vs T2, R 0.000 vs 3.000, pnl 0.00 vs 300.00
  - B1-3in1|GC=F|2026-12-29T00:49:05.741836+00:00: exit_level SL vs T2, R 0.000 vs 1.000, pnl 0.00 vs 100.00
  - B1-3in1|MGC=F|2026-12-29T00:49:05.741836+00:00: exit_level SL vs T2, R 0.000 vs 1.000, pnl 0.00 vs 100.00

## Context features measured

- atr_pct: 302/367 (82.3%)
- dxy_dir: 365/367 (99.5%)
- htf_flow: 0/367 (0.0%)
- red_green: 0/367 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 347.20 USD left, day P/L 247.20, hold=False

