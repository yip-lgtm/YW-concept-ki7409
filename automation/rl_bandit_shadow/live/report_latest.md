# RL bandit live shadow

- Generated: 2026-12-17T23:39:09.142738+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 89 | resolved: 67 | still open: 4 | blocked before paper: 18
- Active policy: hier_ts | bandit take rate: 0.6119

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 41 | 398.40 USD | +3.98 | 36.6% | 913.20 | 1.17 | 116.82% |
| take_all | 67 | 562.81 USD | +5.63 | 35.8% | 1,036.00 | 1.15 | 64.04% |
| crt_stair_only | 15 | -227.80 USD | -2.28 | 26.7% | 840.00 | 0.80 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| B1-3in1 | 11 | 6 | 754.00 | 555.40 | +7.54 |
| CRT | 2 | 1 | -210.00 | -105.00 | -2.10 |
| H-Pattern | 3 | 1 | 46.80 | 156.80 | +0.47 |
| OCS-BTC-5m | 12 | 5 | -212.80 | -1.40 | -2.13 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 13 | 10 | -17.80 | 35.40 | -0.18 |
| TTrades-L12 | 1 | 1 | -105.00 | -105.00 | -1.05 |
| TTrades-L13 | 11 | 6 | -369.59 | -630.00 | -3.70 |
| Two-Yang | 13 | 10 | 520.40 | 335.40 | +5.20 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 11 | 6 | 754.00 |
| OCS-BTC-5m | 12 | 5 | -212.80 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 0 | 0 | 0.00 |

## Reconciliation against the live book

- Matched signals: 55
- Mismatched: 0

## Context features measured

- atr_pct: 76/89 (85.4%)
- dxy_dir: 87/89 (97.8%)
- htf_flow: 0/89 (0.0%)
- red_green: 0/89 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 670.80 USD left, day P/L 570.80, hold=False

