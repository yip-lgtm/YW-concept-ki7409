# RL bandit live shadow

- Generated: 2027-01-01T09:36:44.924670+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 469 | resolved: 290 | still open: 2 | blocked before paper: 177
- Active policy: hier_ts | bandit take rate: 0.5862

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 170 | 1,698.06 USD | +16.98 | 39.4% | 1,831.00 | 1.19 | 76.66% |
| take_all | 290 | 4,656.91 USD | +46.57 | 41.7% | 1,780.02 | 1.32 | 36.87% |
| crt_stair_only | 51 | 1,526.58 USD | +15.27 | 35.3% | 1,470.02 | 1.51 | 85.30% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| Argon-Gold | 1 | 0 | -105.00 | 0.00 | -1.05 |
| B1 | 1 | 1 | -105.00 | -105.00 | -1.05 |
| B1-3in1 | 29 | 22 | 664.00 | 275.40 | +6.64 |
| CRT | 14 | 6 | 891.80 | -168.20 | +8.92 |
| H-Pattern | 9 | 3 | 238.60 | 46.80 | +2.39 |
| OCS-BTC-5m | 72 | 41 | 427.00 | 299.40 | +4.27 |
| RSI-Div | 2 | 1 | 313.60 | 156.80 | +3.14 |
| Stair | 37 | 22 | 634.78 | 862.58 | +6.35 |
| TTrades-Fractal | 1 | 0 | -105.00 | 0.00 | -1.05 |
| TTrades-L12 | 22 | 9 | 566.93 | 200.18 | +5.67 |
| TTrades-L13 | 27 | 15 | 334.60 | -527.70 | +3.35 |
| TTrades-L14 | 32 | 20 | -383.40 | -767.60 | -3.83 |
| Two-Yang | 43 | 30 | 1,284.00 | 1,425.40 | +12.84 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 1 | 1 | -105.00 |
| B1-3in1 | 29 | 22 | 664.00 |
| OCS-BTC-5m | 72 | 41 | 427.00 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 1 | 0 | -105.00 |

## Reconciliation against the live book

- Matched signals: 208
- Mismatched: 5
  - Two-Yang|M2K=F|2026-12-24T15:46:53.864201+00:00: exit_level T2 vs TIMEOUT, R 1.618 vs 0.574, pnl 161.80 vs 57.40
  - Stair|MNQ=F|2026-12-24T21:01:22.741286+00:00: exit_level T2 vs TIMEOUT, R 2.618 vs 1.782, pnl 261.80 vs 178.18
  - CRT|MNQ=F|2026-12-28T03:01:36.461846+00:00: exit_level SL vs T2, R 0.000 vs 3.000, pnl 0.00 vs 300.00
  - B1-3in1|GC=F|2026-12-29T00:49:05.741836+00:00: exit_level SL vs T2, R 0.000 vs 1.000, pnl 0.00 vs 100.00
  - B1-3in1|MGC=F|2026-12-29T00:49:05.741836+00:00: exit_level SL vs T2, R 0.000 vs 1.000, pnl 0.00 vs 100.00

## Context features measured

- atr_pct: 385/469 (82.1%)
- dxy_dir: 467/469 (99.6%)
- htf_flow: 0/469 (0.0%)
- red_green: 0/469 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 785.40 USD left, day P/L 685.40, hold=False

