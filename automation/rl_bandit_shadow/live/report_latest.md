# RL bandit live shadow

- Generated: 2026-12-18T02:02:41.926791+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 92 | resolved: 72 | still open: 1 | blocked before paper: 19
- Active policy: hier_ts | bandit take rate: 0.5972

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 43 | 188.40 USD | +1.88 | 34.9% | 913.20 | 1.07 | 247.03% |
| take_all | 72 | 299.61 USD | +3.00 | 34.7% | 1,036.00 | 1.07 | 120.29% |
| crt_stair_only | 17 | -437.80 USD | -4.38 | 23.5% | 998.20 | 0.68 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| B1-3in1 | 11 | 6 | 754.00 | 555.40 | +7.54 |
| CRT | 2 | 1 | -210.00 | -105.00 | -2.10 |
| H-Pattern | 3 | 1 | 46.80 | 156.80 | +0.47 |
| OCS-BTC-5m | 13 | 5 | -317.80 | -1.40 | -3.18 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 15 | 11 | -227.80 | -69.60 | -2.28 |
| TTrades-L12 | 1 | 1 | -105.00 | -105.00 | -1.05 |
| TTrades-L13 | 13 | 7 | -317.79 | -735.00 | -3.18 |
| Two-Yang | 13 | 10 | 520.40 | 335.40 | +5.20 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 11 | 6 | 754.00 |
| OCS-BTC-5m | 13 | 5 | -317.80 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 0 | 0 | 0.00 |

## Reconciliation against the live book

- Matched signals: 58
- Mismatched: 0

## Context features measured

- atr_pct: 78/92 (84.8%)
- dxy_dir: 90/92 (97.8%)
- htf_flow: 0/92 (0.0%)
- red_green: 0/92 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 370.80 USD left, day P/L 270.80, hold=False

