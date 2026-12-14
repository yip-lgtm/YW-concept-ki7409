# RL bandit live shadow

- Generated: 2026-12-14T10:22:59.526361+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 10 | resolved: 3 | still open: 3 | blocked before paper: 4
- Active policy: hier_ts | bandit take rate: 0.6667

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 2 | 51.80 USD | +0.52 | 50.0% | 105.00 | 1.49 | 302.70% |
| take_all | 3 | -53.20 USD | -0.53 | 33.3% | 210.00 | 0.75 | 0.00% |
| crt_stair_only | 0 | 0.00 USD | +0.00 | 0.0% | 0.00 | 0.00 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| H-Pattern | 1 | 0 | -105.00 | 0.00 | -1.05 |
| OCS-BTC-5m | 1 | 1 | -105.00 | -105.00 | -1.05 |
| Two-Yang | 1 | 1 | 156.80 | 156.80 | +1.57 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 0 | 0 | 0.00 |
| OCS-BTC-5m | 1 | 1 | -105.00 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 0 | 0 | 0.00 |

## Reconciliation against the live book

- Matched signals: 3
- Mismatched: 0

## Context features measured

- atr_pct: 10/10 (100.0%)
- dxy_dir: 8/10 (80.0%)
- htf_flow: 0/10 (0.0%)
- red_green: 0/10 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 0.00 USD left, day P/L -200.00, hold=False

