# RL bandit live shadow

- Generated: 2026-12-15T22:40:35.287157+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 21 | resolved: 14 | still open: 1 | blocked before paper: 6
- Active policy: hier_ts | bandit take rate: 0.6429

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 9 | 564.00 USD | +5.64 | 55.6% | 315.00 | 2.34 | 72.45% |
| take_all | 14 | 562.60 USD | +5.63 | 50.0% | 315.00 | 1.77 | 35.30% |
| crt_stair_only | 4 | 303.60 USD | +3.04 | 50.0% | 210.00 | 2.45 | 169.17% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| H-Pattern | 1 | 0 | -105.00 | 0.00 | -1.05 |
| OCS-BTC-5m | 5 | 2 | -1.40 | 51.80 | -0.01 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 4 | 4 | 303.60 | 303.60 | +3.04 |
| TTrades-L12 | 1 | 1 | -105.00 | -105.00 | -1.05 |
| TTrades-L13 | 1 | 0 | 156.80 | 0.00 | +1.57 |
| Two-Yang | 1 | 1 | 156.80 | 156.80 | +1.57 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 0 | 0 | 0.00 |
| OCS-BTC-5m | 5 | 2 | -1.40 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 0 | 0 | 0.00 |

## Reconciliation against the live book

- Matched signals: 12
- Mismatched: 0

## Context features measured

- atr_pct: 19/21 (90.5%)
- dxy_dir: 19/21 (90.5%)
- htf_flow: 0/21 (0.0%)
- red_green: 0/21 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 261.80 USD left, day P/L 161.80, hold=False

