# RL bandit live shadow

- Generated: 2026-12-15T00:18:42.481193+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 13 | resolved: 7 | still open: 2 | blocked before paper: 4
- Active policy: hier_ts | bandit take rate: 0.7143

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 5 | 460.40 USD | +4.60 | 60.0% | 105.00 | 3.19 | 88.75% |
| take_all | 7 | 250.40 USD | +2.50 | 42.9% | 315.00 | 1.60 | 79.31% |
| crt_stair_only | 2 | 513.60 USD | +5.14 | 100.0% | 0.00 | inf | 100.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| H-Pattern | 1 | 0 | -105.00 | 0.00 | -1.05 |
| OCS-BTC-5m | 2 | 1 | -210.00 | -105.00 | -2.10 |
| Stair | 2 | 2 | 513.60 | 513.60 | +5.14 |
| TTrades-L12 | 1 | 1 | -105.00 | -105.00 | -1.05 |
| Two-Yang | 1 | 1 | 156.80 | 156.80 | +1.57 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 0 | 0 | 0.00 |
| OCS-BTC-5m | 2 | 1 | -210.00 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 0 | 0 | 0.00 |

## Reconciliation against the live book

- Matched signals: 6
- Mismatched: 0

## Context features measured

- atr_pct: 12/13 (92.3%)
- dxy_dir: 11/13 (84.6%)
- htf_flow: 0/13 (0.0%)
- red_green: 0/13 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 100.00 USD left, day P/L 0.00, hold=False

