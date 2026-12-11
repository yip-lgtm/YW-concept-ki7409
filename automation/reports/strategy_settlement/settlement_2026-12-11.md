# Daily Settlement — 2026-12-11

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
- `CRT`: PF>1.5, WR>35%, RR>1.5, n≥10
- `H-Pattern`: PF>0.8, WR>30%, RR>1.0, n≥10
- `OCS-BTC-5m`: PF>1.1, WR>40%, RR>1.0, n≥7
- `RSI-Div`: PF>1.0, WR>50%, RR>1.0, n≥5
- `Stair`: PF>0.8, WR>50%, RR>1.0, n≥10
- `TTrades-Fractal`: PF>1.0, WR>50%, RR>1.0, n≥5
- `TTrades-L12`: PF>1.0, WR>50%, RR>1.0, n≥5
- `TTrades-L13`: PF>1.0, WR>50%, RR>1.0, n≥8
- `TTrades-L14`: PF>1.2, WR>60%, RR>1.0, n≥10
- `Two-Yang`: PF>1.0, WR>30%, RR>1.0, n≥10

## Promoted (0 agents) ⬆
| Agent | Old → New | n | PF | WR | RR | Reason |
|-------|-----------|---|-----|-----|-----|--------|

## Demoted (0 agents) ⬇
| Agent | Old → New | n | PF | WR | RR | Reason |
|-------|-----------|---|-----|-----|-----|--------|

## Held (n≥10, mixed signals — stays flat) (5 agents)
| Agent | Level | n | PF | WR | RR | Why not promoted / demoted |
|-------|-------|---|-----|-----|-----|----------------------------|
| Two-Yang | 5 | 17 | 1.56 | 35.3% | 2.86 | NOT promoted: WR 35.3% ≤ 50.0% | NOT demoted: PF 1.56 > 1.0; RR 2.86 > 1.0 |
| Stair | 7 | 17 | 1.33 | 41.2% | 1.90 | NOT promoted: WR 41.2% ≤ 50.0% | NOT demoted: PF 1.33 > 1.0; RR 1.90 > 1.0 |
| B1-3in1 | 1 | 11 | 1.57 | 54.5% | 1.31 | NOT promoted: — | NOT demoted: PF 1.57 > 1.0; WR 54.5% > 50.0%; RR 1.31 > 1.0; at min_level |
| CRT | 19 | 52 | 1.48 | 32.7% | 3.05 | NOT promoted: WR 32.7% ≤ 50.0% | NOT demoted: PF 1.48 > 1.0; RR 3.05 > 1.0 |
| OCS-BTC-5m | 6 | 12 | 1.16 | 41.7% | 1.62 | NOT promoted: WR 41.7% ≤ 50.0% | NOT demoted: PF 1.16 > 1.0; RR 1.62 > 1.0 |

## Insufficient data (n<10) (11 agents)
| Agent | Level | n | Note |
|-------|-------|---|------|
| H-Pattern | 6 | 9 | need ≥ 10 trades to settle |
| 3-Pushes | 2 | 0 | need ≥ 10 trades to settle |
| RSI-Div | 2 | 2 | need ≥ 10 trades to settle |
| 50-20-Pullback | 2 | 0 | need ≥ 10 trades to settle |
| B1 | 1 | 2 | need ≥ 10 trades to settle |
| Kell-Cycle | 1 | 0 | need ≥ 10 trades to settle |
| TTrades-Fractal | 2 | 1 | need ≥ 10 trades to settle |
| TTrades-L12 | 1 | 3 | need ≥ 10 trades to settle |
| TTrades-L13 | 6 | 9 | need ≥ 10 trades to settle |
| TTrades-L14 | 2 | 2 | need ≥ 10 trades to settle |
| Argon-Gold | 1 | 1 | need ≥ 10 trades to settle |

## Aggregate
- **Promoted (⬆)**: 0
- **Demoted (⬇)**: 0
- **Held (flat)**: 5
- **Insufficient data**: 11
- **Total evaluated**: 16
