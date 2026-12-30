# Daily Settlement — 2026-12-31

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

## Promoted (1 agents) ⬆
| Agent | Old → New | n | PF | WR | RR | Reason |
|-------|-----------|---|-----|-----|-----|--------|
| Two-Yang | 9 → 10 ⬆ | 35 | 1.95 | 42.9% | 2.60 | all 3 conditions met (override: PF>1.0, WR>40%, RR>1.0, n≥10) |

## Demoted (0 agents) ⬇
| Agent | Old → New | n | PF | WR | RR | Reason |
|-------|-----------|---|-----|-----|-----|--------|

## Held (n≥10, mixed signals — stays flat) (7 agents)
| Agent | Level | n | PF | WR | RR | Why not promoted / demoted |
|-------|-------|---|-----|-----|-----|----------------------------|
| Stair | 7 | 32 | 1.15 | 31.2% | 2.52 | NOT promoted: WR 31.2% ≤ 50.0% | NOT demoted: PF 1.15 > 1.0; RR 2.52 > 1.0 |
| B1-3in1 | 1 | 29 | 2.02 | 31.0% | 4.48 | NOT promoted: WR 31.0% ≤ 50.0% | NOT demoted: PF 2.02 > 1.0; RR 4.48 > 1.0; at min_level |
| CRT | 19 | 13 | 2.25 | 23.1% | 7.50 | NOT promoted: WR 23.1% ≤ 50.0% | NOT demoted: PF 2.25 > 1.0; RR 7.50 > 1.0 |
| OCS-BTC-5m | 12 | 64 | 1.22 | 39.1% | 1.91 | NOT promoted: WR 39.1% ≤ 50.0% | NOT demoted: PF 1.22 > 1.0; RR 1.91 > 1.0 |
| TTrades-L12 | 4 | 11 | 1.94 | 54.5% | 1.62 | NOT promoted: — | NOT demoted: PF 1.94 > 1.0; WR 54.5% > 50.0%; RR 1.62 > 1.0 |
| TTrades-L13 | 6 | 21 | 1.78 | 52.4% | 1.62 | NOT promoted: — | NOT demoted: PF 1.78 > 1.0; WR 52.4% > 50.0%; RR 1.62 > 1.0 |
| TTrades-L14 | 4 | 17 | 3.88 | 70.6% | 1.62 | NOT promoted: — | NOT demoted: PF 3.88 > 1.0; WR 70.6% > 50.0%; RR 1.62 > 1.0 |

## Insufficient data (n<10) (8 agents)
| Agent | Level | n | Note |
|-------|-------|---|------|
| H-Pattern | 6 | 6 | need ≥ 10 trades to settle |
| 3-Pushes | 2 | 0 | need ≥ 10 trades to settle |
| RSI-Div | 2 | 1 | need ≥ 10 trades to settle |
| 50-20-Pullback | 2 | 0 | need ≥ 10 trades to settle |
| B1 | 1 | 0 | need ≥ 10 trades to settle |
| Kell-Cycle | 1 | 0 | need ≥ 10 trades to settle |
| TTrades-Fractal | 2 | 1 | need ≥ 10 trades to settle |
| Argon-Gold | 1 | 1 | need ≥ 10 trades to settle |

## Aggregate
- **Promoted (⬆)**: 1
- **Demoted (⬇)**: 0
- **Held (flat)**: 7
- **Insufficient data**: 8
- **Total evaluated**: 16
