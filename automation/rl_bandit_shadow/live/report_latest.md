# RL bandit live shadow

- Generated: 2026-12-17T22:25:01.549447+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 81 | resolved: 60 | still open: 4 | blocked before paper: 17
- Active policy: hier_ts | bandit take rate: 0.6333

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 38 | 713.40 USD | +7.13 | 39.5% | 913.20 | 1.35 | 65.24% |
| take_all | 60 | 1,036.01 USD | +10.36 | 38.3% | 1,036.00 | 1.34 | 53.96% |
| crt_stair_only | 13 | -279.60 USD | -2.80 | 23.1% | 840.00 | 0.73 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| B1-3in1 | 11 | 6 | 754.00 | 555.40 | +7.54 |
| CRT | 2 | 1 | -210.00 | -105.00 | -2.10 |
| H-Pattern | 3 | 1 | 46.80 | 156.80 | +0.47 |
| OCS-BTC-5m | 11 | 5 | -107.80 | -1.40 | -1.08 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 11 | 10 | -69.60 | 35.40 | -0.70 |
| TTrades-L12 | 1 | 1 | -105.00 | -105.00 | -1.05 |
| TTrades-L13 | 7 | 3 | 50.41 | -315.00 | +0.50 |
| Two-Yang | 13 | 10 | 520.40 | 335.40 | +5.20 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 11 | 6 | 754.00 |
| OCS-BTC-5m | 11 | 5 | -107.80 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 0 | 0 | 0.00 |

## Reconciliation against the live book

- Matched signals: 52
- Mismatched: 0

## Context features measured

- atr_pct: 71/81 (87.7%)
- dxy_dir: 79/81 (97.5%)
- htf_flow: 0/81 (0.0%)
- red_green: 0/81 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 709.00 USD left, day P/L 609.00, hold=False

