# Daily Settlement — 2027-01-02

## Rule (Symmetric)
For each agent, over the **14d** rolling window:
- **PROMOTE** (升 1 lv) if: **PF > 1.0** AND **WR > 0.5** AND **RR > 1.0** AND **n ≥ 10**
  - cap at **None**
- **DEMOTE** (降 1 lv) if: **PF ≤ 1.0** AND **WR ≤ 0.5** AND **RR ≤ 1.0** AND **n ≥ 10**
  - enabled: **True** (10/07 user directive)
  - floor at **1**
- Otherwise: **stay flat** (neutral zone — 1-2 of 3 conditions fail)

**Per-agent overrides in force** (LLM-managed, settlement_llm_intervene.py):

- `3-Pushes`: PF>1.0, WR>35%, RR>1.0, n≥5
- `50-20-Pullback`: PF>1.0, WR>35%, RR>1.0, n≥10
- `B1-3in1`: PF>1.0, WR>48%, RR>1.0, n≥10
- `CRT`: PF>1.0, WR>30%, RR>1.0, n≥10
- `H-Pattern`: PF>1.0, WR>45%, RR>1.0, n≥5
- `OCS-BTC-5m`: PF>1.0, WR>35%, RR>1.0, n≥10
- `RSI-Div`: PF>1.0, WR>50%, RR>1.0, n≥5
- `Stair`: PF>0.8, WR>30%, RR>1.0, n≥10
- `TTrades-Fractal`: PF>1.0, WR>50%, RR>1.0, n≥5
- `TTrades-L13`: PF>1.0, WR>43%, RR>1.0, n≥10
- `Two-Yang`: PF>1.0, WR>40%, RR>1.0, n≥10

## Promoted (4 agents) ⬆
| Agent | Old → New | n | PF | WR | RR | Reason |
|-------|-----------|---|-----|-----|-----|--------|
| H-Pattern | 6 → 7 ⬆ | 6 | 2.11 | 50.0% | 2.11 | all 3 conditions met (override: PF>1.0, WR>45%, RR>1.0, n≥5) |
| Stair | 7 → 8 ⬆ | 22 | 1.81 | 40.9% | 2.62 | all 3 conditions met (override: PF>0.8, WR>30%, RR>1.0, n≥10) |
| CRT | 19 → 20 ⬆ | 12 | 5.31 | 33.3% | 10.62 | all 3 conditions met (override: PF>1.0, WR>30%, RR>1.0, n≥10) |
| TTrades-L13 | 6 → 7 ⬆ | 13 | 3.64 | 69.2% | 1.62 | all 3 conditions met (override: PF>1.0, WR>43%, RR>1.0, n≥10) |

## Demoted (0 agents) ⬇
| Agent | Old → New | n | PF | WR | RR | Reason |
|-------|-----------|---|-----|-----|-----|--------|

## Held (n≥10, mixed signals — stays flat) (5 agents)
| Agent | Level | n | PF | WR | RR | Why not promoted / demoted |
|-------|-------|---|-----|-----|-----|----------------------------|
| Two-Yang | 10 | 31 | 1.57 | 41.9% | 2.18 | NOT promoted: WR 41.9% ≤ 50.0% | NOT demoted: PF 1.57 > 1.0; RR 2.18 > 1.0 |
| B1-3in1 | 1 | 18 | 0.60 | 16.7% | 3.00 | NOT promoted: PF 0.60 ≤ 1.0; WR 16.7% ≤ 50.0% | NOT demoted: RR 3.00 > 1.0; at min_level |
| OCS-BTC-5m | 12 | 60 | 1.08 | 38.3% | 1.73 | NOT promoted: WR 38.3% ≤ 50.0% | NOT demoted: PF 1.08 > 1.0; RR 1.73 > 1.0 |
| TTrades-L12 | 4 | 11 | 1.94 | 54.5% | 1.62 | NOT promoted: — | NOT demoted: PF 1.94 > 1.0; WR 54.5% > 50.0%; RR 1.62 > 1.0 |
| TTrades-L14 | 4 | 17 | 3.88 | 70.6% | 1.62 | NOT promoted: — | NOT demoted: PF 3.88 > 1.0; WR 70.6% > 50.0%; RR 1.62 > 1.0 |

## Insufficient data (n<10) (8 agents)
| Agent | Level | n | Note |
|-------|-------|---|------|
| H-Pattern | 7 | 6 | need ≥ 10 trades to settle |
| 3-Pushes | 2 | 0 | need ≥ 10 trades to settle |
| RSI-Div | 2 | 1 | need ≥ 10 trades to settle |
| 50-20-Pullback | 2 | 0 | need ≥ 10 trades to settle |
| B1 | 1 | 1 | need ≥ 10 trades to settle |
| Kell-Cycle | 1 | 0 | need ≥ 10 trades to settle |
| TTrades-Fractal | 2 | 1 | need ≥ 10 trades to settle |
| Argon-Gold | 1 | 1 | need ≥ 10 trades to settle |

## Aggregate
- **Promoted (⬆)**: 4
- **Demoted (⬇)**: 0
- **Held (flat)**: 5
- **Insufficient data**: 8
- **Total evaluated**: 16
