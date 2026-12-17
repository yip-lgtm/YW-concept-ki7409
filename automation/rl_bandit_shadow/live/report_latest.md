# RL bandit live shadow

- Generated: 2026-12-17T20:06:26.423417+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 78 | resolved: 58 | still open: 3 | blocked before paper: 17
- Active policy: hier_ts | bandit take rate: 0.6379

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 37 | 556.60 USD | +5.57 | 37.8% | 913.20 | 1.28 | 83.61% |
| take_all | 58 | 984.21 USD | +9.84 | 37.9% | 1,036.00 | 1.33 | 51.53% |
| crt_stair_only | 13 | -279.60 USD | -2.80 | 23.1% | 840.00 | 0.73 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| B1-3in1 | 10 | 5 | 597.20 | 398.60 | +5.97 |
| CRT | 2 | 1 | -210.00 | -105.00 | -2.10 |
| H-Pattern | 3 | 1 | 46.80 | 156.80 | +0.47 |
| OCS-BTC-5m | 10 | 5 | -2.80 | -1.40 | -0.03 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 11 | 10 | -69.60 | 35.40 | -0.70 |
| TTrades-L12 | 1 | 1 | -105.00 | -105.00 | -1.05 |
| TTrades-L13 | 7 | 3 | 50.41 | -315.00 | +0.50 |
| Two-Yang | 13 | 10 | 520.40 | 335.40 | +5.20 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 10 | 5 | 597.20 |
| OCS-BTC-5m | 10 | 5 | -2.80 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 0 | 0 | 0.00 |

## Reconciliation against the live book

- Matched signals: 50
- Mismatched: 0

## Context features measured

- atr_pct: 69/78 (88.5%)
- dxy_dir: 76/78 (97.4%)
- htf_flow: 0/78 (0.0%)
- red_green: 0/78 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 647.20 USD left, day P/L 547.20, hold=False

