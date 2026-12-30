# RL bandit live shadow

- Generated: 2026-12-30T23:40:05.745930+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 446 | resolved: 280 | still open: 4 | blocked before paper: 162
- Active policy: hier_ts | bandit take rate: 0.5857

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 164 | 1,142.66 USD | +11.43 | 37.8% | 1,831.00 | 1.13 | 113.92% |
| take_all | 280 | 3,898.00 USD | +38.98 | 40.7% | 1,780.02 | 1.27 | 44.05% |
| crt_stair_only | 50 | 1,369.78 USD | +13.70 | 34.0% | 1,470.02 | 1.46 | 95.07% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| Argon-Gold | 1 | 0 | -105.00 | 0.00 | -1.05 |
| B1-3in1 | 29 | 22 | 664.00 | 275.40 | +6.64 |
| CRT | 13 | 5 | 735.00 | -325.00 | +7.35 |
| H-Pattern | 8 | 3 | 81.80 | 46.80 | +0.82 |
| OCS-BTC-5m | 70 | 39 | 237.00 | 109.40 | +2.37 |
| RSI-Div | 2 | 1 | 313.60 | 156.80 | +3.14 |
| Stair | 37 | 22 | 634.78 | 862.58 | +6.35 |
| TTrades-L12 | 20 | 7 | 253.33 | -113.42 | +2.53 |
| TTrades-L13 | 26 | 15 | 177.89 | -527.70 | +1.78 |
| TTrades-L14 | 32 | 20 | -383.40 | -767.60 | -3.83 |
| Two-Yang | 42 | 30 | 1,289.00 | 1,425.40 | +12.89 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 29 | 22 | 664.00 |
| OCS-BTC-5m | 70 | 39 | 237.00 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 1 | 0 | -105.00 |

## Reconciliation against the live book

- Matched signals: 202
- Mismatched: 5
  - Two-Yang|M2K=F|2026-12-24T15:46:53.864201+00:00: exit_level T2 vs TIMEOUT, R 1.618 vs 0.574, pnl 161.80 vs 57.40
  - Stair|MNQ=F|2026-12-24T21:01:22.741286+00:00: exit_level T2 vs TIMEOUT, R 2.618 vs 1.782, pnl 261.80 vs 178.18
  - CRT|MNQ=F|2026-12-28T03:01:36.461846+00:00: exit_level SL vs T2, R 0.000 vs 3.000, pnl 0.00 vs 300.00
  - B1-3in1|GC=F|2026-12-29T00:49:05.741836+00:00: exit_level SL vs T2, R 0.000 vs 1.000, pnl 0.00 vs 100.00
  - B1-3in1|MGC=F|2026-12-29T00:49:05.741836+00:00: exit_level SL vs T2, R 0.000 vs 1.000, pnl 0.00 vs 100.00

## Context features measured

- atr_pct: 364/446 (81.6%)
- dxy_dir: 444/446 (99.6%)
- htf_flow: 0/446 (0.0%)
- red_green: 0/446 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 161.80 USD left, day P/L 61.80, hold=False

