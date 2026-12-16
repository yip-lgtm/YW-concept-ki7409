# RL bandit live shadow

- Generated: 2026-12-16T00:20:58.842076+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 21 | resolved: 15 | still open: 0 | blocked before paper: 6
- Active policy: hier_ts | bandit take rate: 0.6667

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 10 | 820.80 USD | +8.21 | 60.0% | 315.00 | 2.95 | 50.39% |
| take_all | 15 | 819.40 USD | +8.19 | 53.3% | 315.00 | 2.11 | 50.48% |
| crt_stair_only | 5 | 560.40 USD | +5.60 | 60.0% | 210.00 | 3.67 | 91.65% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| H-Pattern | 1 | 0 | -105.00 | 0.00 | -1.05 |
| OCS-BTC-5m | 5 | 2 | -1.40 | 51.80 | -0.01 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 5 | 5 | 560.40 | 560.40 | +5.60 |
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

