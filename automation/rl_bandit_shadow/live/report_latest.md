# RL bandit live shadow

- Generated: 2026-12-17T07:50:24.006876+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 50 | resolved: 36 | still open: 4 | blocked before paper: 10
- Active policy: hier_ts | bandit take rate: 0.6111

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 22 | 484.40 USD | +4.84 | 40.9% | 440.00 | 1.42 | 96.08% |
| take_all | 36 | 99.80 USD | +1.00 | 33.3% | 876.40 | 1.05 | 361.12% |
| crt_stair_only | 6 | 455.40 USD | +4.55 | 50.0% | 210.00 | 2.45 | 112.78% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| B1-3in1 | 7 | 3 | 126.80 | 85.00 | +1.27 |
| CRT | 1 | 0 | -105.00 | 0.00 | -1.05 |
| H-Pattern | 2 | 0 | -110.00 | 0.00 | -1.10 |
| OCS-BTC-5m | 8 | 4 | -316.40 | -158.20 | -3.16 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 5 | 5 | 560.40 | 560.40 | +5.60 |
| TTrades-L12 | 1 | 1 | -105.00 | -105.00 | -1.05 |
| TTrades-L13 | 4 | 2 | -158.20 | -210.00 | -1.58 |
| Two-Yang | 7 | 6 | 50.40 | 155.40 | +0.50 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 7 | 3 | 126.80 |
| OCS-BTC-5m | 8 | 4 | -316.40 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 0 | 0 | 0.00 |

## Reconciliation against the live book

- Matched signals: 31
- Mismatched: 0

## Context features measured

- atr_pct: 45/50 (90.0%)
- dxy_dir: 48/50 (96.0%)
- htf_flow: 0/50 (0.0%)
- red_green: 0/50 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 0.00 USD left, day P/L -376.40, hold=False

