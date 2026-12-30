# RL bandit live shadow

- Generated: 2026-12-30T08:15:39.208027+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 424 | resolved: 263 | still open: 4 | blocked before paper: 157
- Active policy: hier_ts | bandit take rate: 0.5779

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 152 | 131.80 USD | +1.32 | 36.2% | 1,831.00 | 1.02 | 395.90% |
| take_all | 263 | 2,526.74 USD | +25.27 | 39.5% | 1,780.02 | 1.18 | 36.80% |
| crt_stair_only | 45 | 447.58 USD | +4.48 | 28.9% | 1,470.02 | 1.16 | 114.75% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| Argon-Gold | 1 | 0 | -105.00 | 0.00 | -1.05 |
| B1-3in1 | 26 | 19 | 579.00 | 190.40 | +5.79 |
| CRT | 13 | 5 | 735.00 | -325.00 | +7.35 |
| H-Pattern | 8 | 3 | 81.80 | 46.80 | +0.82 |
| OCS-BTC-5m | 68 | 37 | 185.20 | 57.60 | +1.85 |
| RSI-Div | 2 | 1 | 313.60 | 156.80 | +3.14 |
| Stair | 32 | 18 | -287.42 | 197.18 | -2.87 |
| TTrades-L12 | 19 | 7 | 96.53 | -113.42 | +0.96 |
| TTrades-L13 | 24 | 13 | -135.77 | -841.36 | -1.36 |
| TTrades-L14 | 30 | 19 | -435.20 | -662.60 | -4.35 |
| Two-Yang | 40 | 30 | 1,499.00 | 1,425.40 | +14.99 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 26 | 19 | 579.00 |
| OCS-BTC-5m | 68 | 37 | 185.20 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 1 | 0 | -105.00 |

## Reconciliation against the live book

- Matched signals: 190
- Mismatched: 5
  - Two-Yang|M2K=F|2026-12-24T15:46:53.864201+00:00: exit_level T2 vs TIMEOUT, R 1.618 vs 0.574, pnl 161.80 vs 57.40
  - Stair|MNQ=F|2026-12-24T21:01:22.741286+00:00: exit_level T2 vs TIMEOUT, R 2.618 vs 1.782, pnl 261.80 vs 178.18
  - CRT|MNQ=F|2026-12-28T03:01:36.461846+00:00: exit_level SL vs T2, R 0.000 vs 3.000, pnl 0.00 vs 300.00
  - B1-3in1|GC=F|2026-12-29T00:49:05.741836+00:00: exit_level SL vs T2, R 0.000 vs 1.000, pnl 0.00 vs 100.00
  - B1-3in1|MGC=F|2026-12-29T00:49:05.741836+00:00: exit_level SL vs T2, R 0.000 vs 1.000, pnl 0.00 vs 100.00

## Context features measured

- atr_pct: 347/424 (81.8%)
- dxy_dir: 422/424 (99.5%)
- htf_flow: 0/424 (0.0%)
- red_green: 0/424 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 1,009.00 USD left, day P/L 909.00, hold=False

