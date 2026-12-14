# RL bandit live shadow

- Generated: 2026-12-14T04:00:46.074501+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 3 | resolved: 2 | still open: 0 | blocked before paper: 1
- Active policy: hier_ts | bandit take rate: 0.5

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 1 | 156.80 USD | +1.57 | 100.0% | 0.00 | inf | 100.00% |
| take_all | 2 | 51.80 USD | +0.52 | 50.0% | 105.00 | 1.49 | 302.70% |
| crt_stair_only | 0 | 0.00 USD | +0.00 | 0.0% | 0.00 | 0.00 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| H-Pattern | 1 | 0 | -105.00 | 0.00 | -1.05 |
| Two-Yang | 1 | 1 | 156.80 | 156.80 | +1.57 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 0 | 0 | 0.00 |
| OCS-BTC-5m | 0 | 0 | 0.00 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 0 | 0 | 0.00 |

## Reconciliation against the live book

- Matched signals: 2
- Mismatched: 0

## Context features measured

- atr_pct: 3/3 (100.0%)
- dxy_dir: 1/3 (33.3%)
- htf_flow: 0/3 (0.0%)
- red_green: 0/3 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 0.00 USD left, day P/L -100.00, hold=False

