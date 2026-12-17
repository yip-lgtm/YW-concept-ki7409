# RL bandit live shadow

- Generated: 2026-12-17T16:58:02.019416+00:00
- Shadow only: the live system traded every signal it gated through. This ledger records what a bandit would have done with the same signals.
- Intents: 65 | resolved: 50 | still open: 3 | blocked before paper: 12
- Active policy: hier_ts | bandit take rate: 0.64

## Paper books

| group | n | net P/L | net R | win rate | max DD | PF | best-day share |
|---|---|---|---|---|---|---|---|
| bandit | 32 | 358.00 USD | +3.58 | 37.5% | 913.20 | 1.19 | 130.00% |
| take_all | 50 | 477.02 USD | +4.77 | 36.0% | 1,036.00 | 1.17 | 75.55% |
| crt_stair_only | 13 | -279.60 USD | -2.80 | 23.1% | 840.00 | 0.73 | 0.00% |

## Per strategy

| strategy | resolved | bandit taken | all net P/L | bandit net P/L | net R |
|---|---|---|---|---|---|
| B1-3in1 | 8 | 4 | 283.60 | 241.80 | +2.84 |
| CRT | 2 | 1 | -210.00 | -105.00 | -2.10 |
| H-Pattern | 2 | 0 | -110.00 | 0.00 | -1.10 |
| OCS-BTC-5m | 10 | 5 | -2.80 | -1.40 | -0.03 |
| RSI-Div | 1 | 1 | 156.80 | 156.80 | +1.57 |
| Stair | 11 | 10 | -69.60 | 35.40 | -0.70 |
| TTrades-L12 | 1 | 1 | -105.00 | -105.00 | -1.05 |
| TTrades-L13 | 6 | 3 | -106.38 | -315.00 | -1.06 |
| Two-Yang | 9 | 7 | 640.40 | 450.40 | +6.40 |

## Coverage of the strategies with no backtest data

| strategy | resolved | bandit taken | net P/L |
|---|---|---|---|
| B1 | 0 | 0 | 0.00 |
| B1-3in1 | 8 | 4 | 283.60 |
| OCS-BTC-5m | 10 | 5 | -2.80 |
| TTrades | 0 | 0 | 0.00 |
| Argon-Gold | 0 | 0 | 0.00 |

## Reconciliation against the live book

- Matched signals: 43
- Mismatched: 0

## Context features measured

- atr_pct: 57/65 (87.7%)
- dxy_dir: 63/65 (96.9%)
- htf_flow: 0/65 (0.0%)
- red_green: 0/65 (0.0%)

## Apex buffer

- PAAPEX…091: buffer 100.00 USD left, day P/L 0.00, hold=False

