# RL bandit live shadow

- Generated: 2026-12-29T22:46:45.901611+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 407 | resolved: 248 | still open: 8 | blocked before paper: 151
- Active policy: hier_ts | bandit take rate: 0.5766

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 143 | 153.16 USD | +1.53 | 37.1% | 1,831.00 | 1.02 | 340.69% |
| take_all | 248 | 2,578.10 USD | +25.78 | 40.3% | 1,780.02 | 1.20 | 36.06% |
| crt_stair_only | 42 | 362.58 USD | +3.63 | 28.6% | 1,470.02 | 1.14 | 141.65% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| Argon-Gold | 1 | 0 | -105.00 | 0.00 | -1.05 |
| B1-3in1 | 21 | 15 | 504.00 | 210.40 | +5.04 |
| CRT | 11 | 4 | 545.00 | -220.00 | +5.45 |
| H-Pattern | 8 | 3 | 81.80 | 46.80 | +0.82 |
| OCS-BTC-5m | 68 | 37 | 185.20 | 57.60 | +1.85 |
| RSI-Div | 2 | 1 | 313.60 | 156.80 | +3.14 |
| Stair | 31 | 18 | -182.42 | 197.18 | -1.82 |
| TTrades-L12 | 19 | 7 | 96.53 | -113.42 | +0.96 |
| TTrades-L13 | 23 | 12 | -292.61 | -998.20 | -2.93 |
| TTrades-L14 | 29 | 19 | -330.20 | -662.60 | -3.30 |
| Two-Yang | 35 | 27 | 1,762.20 | 1,478.60 | +17.62 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 21 | 15 | 504.00 |
| OCS-BTC-5m | 68 | 37 | 185.20 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 1 | 0 | -105.00 |

## Reconciliation against the live book

- Matched signals: 177
- Mismatched: 5
  - Two-Yang|M2K=F|2026-12-24T15:46:53.864201+00:00: exit_level T2 vs TIMEOUT, R 1.618 vs 0.574, pnl 161.80 vs 57.40
  - Stair|MNQ=F|2026-12-24T21:01:22.741286+00:00: exit_level T2 vs TIMEOUT, R 2.618 vs 1.782, pnl 261.80 vs 178.18
  - CRT|MNQ=F|2026-12-28T03:01:36.461846+00:00: exit_level SL vs T2, R 0.000 vs 3.000, pnl 0.00 vs 300.00
  - B1-3in1|GC=F|2026-12-29T00:49:05.741836+00:00: exit_level SL vs T2, R 0.000 vs 1.000, pnl 0.00 vs 100.00
  - B1-3in1|MGC=F|2026-12-29T00:49:05.741836+00:00: exit_level SL vs T2, R 0.000 vs 1.000, pnl 0.00 vs 100.00

## Context features measured

- atr_pct: 332/407 (81.6%)
- dxy_dir: 405/407 (99.5%)
- htf_flow: 0/407 (0.0%)
- red_green: 0/407 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 1,047.20 USD left, day P/L 947.20, hold=False

