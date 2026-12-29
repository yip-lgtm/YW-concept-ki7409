# Daily Settlement — 2026-12-30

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
- `CRT`: PF>1.2, WR>40%, RR>1.8, n≥20
- `H-Pattern`: PF>1.0, WR>45%, RR>1.0, n≥5
- `OCS-BTC-5m`: PF>1.0, WR>35%, RR>1.0, n≥10
- `RSI-Div`: PF>1.0, WR>50%, RR>1.0, n≥5
- `Stair`: PF>0.8, WR>30%, RR>1.0, n≥10
- `TTrades-Fractal`: PF>1.0, WR>50%, RR>1.0, n≥5
- `TTrades-L12`: PF>1.0, WR>50%, RR>1.0, n≥5
- `TTrades-L13`: PF>1.0, WR>43%, RR>1.0, n≥10
- `TTrades-L14`: PF>1.0, WR>50%, RR>1.0, n≥7
- `Two-Yang`: PF>1.0, WR>40%, RR>1.0, n≥10

## Promoted (3 agents) ⬆
| Agent | Old → New | n | PF | WR | RR | Reason |
|-------|-----------|---|-----|-----|-----|--------|
| OCS-BTC-5m | 10 → 11 ⬆ | 62 | 1.11 | 37.1% | 1.89 | all 3 conditions met (override: PF>1.0, WR>35%, RR>1.0, n≥10) |
| TTrades-L12 | 2 → 3 ⬆ | 9 | 2.02 | 55.6% | 1.62 | all 3 conditions met (override: PF>1.0, WR>50%, RR>1.0, n≥5) |
| TTrades-L14 | 2 → 3 ⬆ | 13 | 2.59 | 61.5% | 1.62 | all 3 conditions met (override: PF>1.0, WR>50%, RR>1.0, n≥7) |

## Demoted (0 agents) ⬇
| Agent | Old → New | n | PF | WR | RR | Reason |
|-------|-----------|---|-----|-----|-----|--------|

## Held (n≥10, mixed signals — stays flat) (5 agents)
| Agent | Level | n | PF | WR | RR | Why not promoted / demoted |
|-------|-------|---|-----|-----|-----|----------------------------|
| Two-Yang | 9 | 34 | 2.34 | 47.1% | 2.64 | NOT promoted: WR 47.1% ≤ 50.0% | NOT demoted: PF 2.34 > 1.0; RR 2.64 > 1.0 |
| Stair | 7 | 27 | 0.87 | 25.9% | 2.48 | NOT promoted: PF 0.87 ≤ 1.0; WR 25.9% ≤ 50.0% | NOT demoted: RR 2.48 > 1.0 |
| B1-3in1 | 1 | 21 | 1.68 | 33.3% | 3.36 | NOT promoted: WR 33.3% ≤ 50.0% | NOT demoted: PF 1.68 > 1.0; RR 3.36 > 1.0; at min_level |
| CRT | 19 | 11 | 2.00 | 18.2% | 9.00 | NOT promoted: WR 18.2% ≤ 50.0% | NOT demoted: PF 2.00 > 1.0; RR 9.00 > 1.0 |
| TTrades-L13 | 6 | 21 | 1.21 | 42.9% | 1.62 | NOT promoted: WR 42.9% ≤ 50.0% | NOT demoted: PF 1.21 > 1.0; RR 1.62 > 1.0 |

## Insufficient data (n<10) (9 agents)
| Agent | Level | n | Note |
|-------|-------|---|------|
| H-Pattern | 6 | 7 | need ≥ 10 trades to settle |
| 3-Pushes | 2 | 0 | need ≥ 10 trades to settle |
| RSI-Div | 2 | 1 | need ≥ 10 trades to settle |
| 50-20-Pullback | 2 | 0 | need ≥ 10 trades to settle |
| B1 | 1 | 0 | need ≥ 10 trades to settle |
| Kell-Cycle | 1 | 0 | need ≥ 10 trades to settle |
| TTrades-Fractal | 2 | 0 | need ≥ 10 trades to settle |
| TTrades-L12 | 3 | 9 | need ≥ 10 trades to settle |
| Argon-Gold | 1 | 1 | need ≥ 10 trades to settle |

## Aggregate
- **Promoted (⬆)**: 3
- **Demoted (⬇)**: 0
- **Held (flat)**: 5
- **Insufficient data**: 9
- **Total evaluated**: 16
