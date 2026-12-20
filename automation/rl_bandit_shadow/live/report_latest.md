# RL bandit live shadow

- Generated: 2026-12-20T02:04:16.600782+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 116 | resolved: 84 | still open: 1 | blocked before paper: 31
- Active policy: hier_ts | bandit take rate: 0.5476

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 46 | -126.60 USD | -1.27 | 32.6% | 1,051.00 | 0.96 | 0.00% |
| take_all | 84 | 715.01 USD | +7.15 | 36.9% | 1,036.00 | 1.16 | 50.40% |
| crt_stair_only | 17 | -437.80 USD | -4.38 | 23.5% | 998.20 | 0.68 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| B1-3in1 | 12 | 7 | 649.00 | 450.40 | +6.49 |
| CRT | 2 | 1 | -210.00 | -105.00 | -2.10 |
| H-Pattern | 3 | 1 | 46.80 | 156.80 | +0.47 |
| OCS-BTC-5m | 23 | 7 | 207.60 | -211.40 | +2.08 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 15 | 11 | -227.80 | -69.60 | -2.28 |
| TTrades-L12 | 1 | 1 | -105.00 | -105.00 | -1.05 |
| TTrades-L13 | 13 | 7 | -317.79 | -735.00 | -3.18 |
| Two-Yang | 14 | 10 | 515.40 | 335.40 | +5.15 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 12 | 7 | 649.00 |
| OCS-BTC-5m | 23 | 7 | 207.60 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 0 | 0 | 0.00 |

## Reconciliation against the live book

- Matched signals: 70
- Mismatched: 0

## Context features measured

- atr_pct: 101/116 (87.1%)
- dxy_dir: 114/116 (98.3%)
- htf_flow: 0/116 (0.0%)
- red_green: 0/116 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 60.00 USD left, day P/L -40.00, hold=False

