# RL bandit live shadow

- Generated: 2027-01-02T19:04:50.068302+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 495 | resolved: 306 | still open: 0 | blocked before paper: 189
- Active policy: hier_ts | bandit take rate: 0.5784

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 177 | 2,148.46 USD | +21.48 | 40.7% | 1,831.00 | 1.24 | 60.59% |
| take_all | 306 | 4,462.31 USD | +44.62 | 41.5% | 1,780.02 | 1.29 | 38.48% |
| crt_stair_only | 51 | 1,526.58 USD | +15.27 | 35.3% | 1,470.02 | 1.51 | 85.30% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| Argon-Gold | 1 | 0 | -105.00 | 0.00 | -1.05 |
| B1 | 1 | 1 | -105.00 | -105.00 | -1.05 |
| B1-3in1 | 29 | 22 | 664.00 | 275.40 | +6.64 |
| CRT | 14 | 6 | 891.80 | -168.20 | +8.92 |
| H-Pattern | 10 | 4 | 395.40 | 203.60 | +3.95 |
| OCS-BTC-5m | 81 | 45 | 82.00 | 279.40 | +0.82 |
| RSI-Div | 2 | 1 | 313.60 | 156.80 | +3.14 |
| Stair | 37 | 22 | 634.78 | 862.58 | +6.35 |
| TTrades-Fractal | 1 | 0 | -105.00 | 0.00 | -1.05 |
| TTrades-L12 | 22 | 9 | 566.93 | 200.18 | +5.67 |
| TTrades-L13 | 30 | 17 | 543.20 | -214.10 | +5.43 |
| TTrades-L14 | 33 | 20 | -488.40 | -767.60 | -4.88 |
| Two-Yang | 45 | 30 | 1,174.00 | 1,425.40 | +11.74 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 1 | 1 | -105.00 |
| B1-3in1 | 29 | 22 | 664.00 |
| OCS-BTC-5m | 81 | 45 | 82.00 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 1 | 0 | -105.00 |

## Reconciliation against the live book

- Matched signals: 220
- Mismatched: 5
  - Two-Yang|M2K=F|2026-12-24T15:46:53.864201+00:00: exit_level T2 vs TIMEOUT, R 1.618 vs 0.574, pnl 161.80 vs 57.40
  - Stair|MNQ=F|2026-12-24T21:01:22.741286+00:00: exit_level T2 vs TIMEOUT, R 2.618 vs 1.782, pnl 261.80 vs 178.18
  - CRT|MNQ=F|2026-12-28T03:01:36.461846+00:00: exit_level SL vs T2, R 0.000 vs 3.000, pnl 0.00 vs 300.00
  - B1-3in1|GC=F|2026-12-29T00:49:05.741836+00:00: exit_level SL vs T2, R 0.000 vs 1.000, pnl 0.00 vs 100.00
  - B1-3in1|MGC=F|2026-12-29T00:49:05.741836+00:00: exit_level SL vs T2, R 0.000 vs 1.000, pnl 0.00 vs 100.00

## Context features measured

- atr_pct: 409/495 (82.6%)
- dxy_dir: 493/495 (99.6%)
- htf_flow: 0/495 (0.0%)
- red_green: 0/495 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 261.80 USD left, day P/L 161.80, hold=False

