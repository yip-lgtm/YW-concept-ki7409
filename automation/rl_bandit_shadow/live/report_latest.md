# RL bandit live shadow

- Generated: 2026-12-25T21:33:30.029088+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 279 | resolved: 150 | still open: 15 | blocked before paper: 114
- Active policy: hier_ts | bandit take rate: 0.6067

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 91 | -194.40 USD | -1.94 | 33.0% | 1,831.00 | 0.96 | 0.00% |
| take_all | 150 | 1,264.83 USD | +12.65 | 37.3% | 1,036.00 | 1.16 | 53.65% |
| crt_stair_only | 18 | -542.80 USD | -5.43 | 22.2% | 1,103.20 | 0.63 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| Argon-Gold | 1 | 0 | -105.00 | 0.00 | -1.05 |
| B1-3in1 | 14 | 9 | 739.00 | 540.40 | +7.39 |
| CRT | 2 | 1 | -210.00 | -105.00 | -2.10 |
| H-Pattern | 5 | 2 | 66.80 | 51.80 | +0.67 |
| OCS-BTC-5m | 52 | 30 | 32.60 | -516.40 | +0.33 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 16 | 11 | -332.80 | -69.60 | -3.33 |
| TTrades-L12 | 6 | 3 | -106.40 | -315.00 | -1.06 |
| TTrades-L13 | 19 | 11 | -424.17 | -893.20 | -4.24 |
| TTrades-L14 | 10 | 5 | 259.00 | -263.20 | +2.59 |
| Two-Yang | 24 | 18 | 1,189.00 | 1,219.00 | +11.89 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 14 | 9 | 739.00 |
| OCS-BTC-5m | 52 | 30 | 32.60 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 1 | 0 | -105.00 |

## Reconciliation against the live book

- Matched signals: 115
- Mismatched: 0

## Context features measured

- atr_pct: 233/279 (83.5%)
- dxy_dir: 277/279 (99.3%)
- htf_flow: 0/279 (0.0%)
- red_green: 0/279 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 261.80 USD left, day P/L 161.80, hold=False

