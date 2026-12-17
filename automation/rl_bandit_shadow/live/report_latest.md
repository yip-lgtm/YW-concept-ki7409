# RL bandit live shadow

- Generated: 2026-12-17T18:20:35.336476+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 67 | resolved: 52 | still open: 3 | blocked before paper: 12
- Active policy: hier_ts | bandit take rate: 0.6538

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 34 | 509.80 USD | +5.10 | 38.2% | 913.20 | 1.27 | 91.29% |
| take_all | 52 | 628.82 USD | +6.29 | 36.5% | 1,036.00 | 1.22 | 57.31% |
| crt_stair_only | 13 | -279.60 USD | -2.80 | 23.1% | 840.00 | 0.73 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| B1-3in1 | 8 | 4 | 283.60 | 241.80 | +2.84 |
| CRT | 2 | 1 | -210.00 | -105.00 | -2.10 |
| H-Pattern | 3 | 1 | 46.80 | 156.80 | +0.47 |
| OCS-BTC-5m | 10 | 5 | -2.80 | -1.40 | -0.03 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 11 | 10 | -69.60 | 35.40 | -0.70 |
| TTrades-L12 | 1 | 1 | -105.00 | -105.00 | -1.05 |
| TTrades-L13 | 6 | 3 | -106.38 | -315.00 | -1.06 |
| Two-Yang | 10 | 8 | 635.40 | 445.40 | +6.35 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 8 | 4 | 283.60 |
| OCS-BTC-5m | 10 | 5 | -2.80 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 0 | 0 | 0.00 |

## Reconciliation against the live book

- Matched signals: 45
- Mismatched: 0

## Context features measured

- atr_pct: 59/67 (88.1%)
- dxy_dir: 65/67 (97.0%)
- htf_flow: 0/67 (0.0%)
- red_green: 0/67 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 261.80 USD left, day P/L 161.80, hold=False

