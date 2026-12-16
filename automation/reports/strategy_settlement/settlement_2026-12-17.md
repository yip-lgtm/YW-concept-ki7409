# Daily Settlement — 2026-12-17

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
- `CRT`: PF>1.2, WR>40%, RR>1.8, n≥20
- `H-Pattern`: PF>0.8, WR>30%, RR>1.0, n≥10
- `OCS-BTC-5m`: PF>1.1, WR>40%, RR>1.0, n≥7
- `RSI-Div`: PF>1.0, WR>50%, RR>1.0, n≥5
- `Stair`: PF>0.8, WR>50%, RR>1.0, n≥10
- `TTrades-Fractal`: PF>1.0, WR>50%, RR>1.0, n≥5
- `TTrades-L12`: PF>1.0, WR>50%, RR>1.0, n≥5
- `TTrades-L13`: PF>1.0, WR>50%, RR>1.0, n≥8
- `TTrades-L14`: PF>1.2, WR>60%, RR>1.0, n≥10
- `Two-Yang`: PF>1.0, WR>30%, RR>1.0, n≥10

## Promoted (1 agents) ⬆
| Agent | Old → New | n | PF | WR | RR | Reason |
|-------|-----------|---|-----|-----|-----|--------|
| Two-Yang | 5 → 6 ⬆ | 22 | 1.43 | 36.4% | 2.50 | all 3 conditions met (override: PF>1.0, WR>30%, RR>1.0, n≥10) |

## Demoted (0 agents) ⬇
| Agent | Old → New | n | PF | WR | RR | Reason |
|-------|-----------|---|-----|-----|-----|--------|

## Held (n≥10, mixed signals — stays flat) (5 agents)
| Agent | Level | n | PF | WR | RR | Why not promoted / demoted |
|-------|-------|---|-----|-----|-----|----------------------------|
| H-Pattern | 6 | 10 | 0.76 | 30.0% | 1.76 | NOT promoted: PF 0.76 ≤ 1.0; WR 30.0% ≤ 50.0% | NOT demoted: RR 1.76 > 1.0 |
| Stair | 7 | 22 | 2.16 | 50.0% | 2.16 | NOT promoted: WR 50.0% ≤ 50.0% | NOT demoted: PF 2.16 > 1.0; RR 2.16 > 1.0 |
| CRT | 19 | 28 | 1.21 | 39.3% | 1.87 | NOT promoted: WR 39.3% ≤ 50.0% | NOT demoted: PF 1.21 > 1.0; RR 1.87 > 1.0 |
| OCS-BTC-5m | 6 | 20 | 0.87 | 35.0% | 1.62 | NOT promoted: PF 0.87 ≤ 1.0; WR 35.0% ≤ 50.0% | NOT demoted: RR 1.62 > 1.0 |
| TTrades-L13 | 6 | 12 | 8.09 | 83.3% | 1.62 | NOT promoted: — | NOT demoted: PF 8.09 > 1.0; WR 83.3% > 50.0%; RR 1.62 > 1.0 |

## Insufficient data (n<10) (10 agents)
| Agent | Level | n | Note |
|-------|-------|---|------|
| 3-Pushes | 2 | 0 | need ≥ 10 trades to settle |
| RSI-Div | 2 | 3 | need ≥ 10 trades to settle |
| 50-20-Pullback | 2 | 0 | need ≥ 10 trades to settle |
| B1 | 1 | 2 | need ≥ 10 trades to settle |
| B1-3in1 | 1 | 5 | need ≥ 10 trades to settle |
| Kell-Cycle | 1 | 0 | need ≥ 10 trades to settle |
| TTrades-Fractal | 2 | 0 | need ≥ 10 trades to settle |
| TTrades-L12 | 1 | 4 | need ≥ 10 trades to settle |
| TTrades-L14 | 2 | 2 | need ≥ 10 trades to settle |
| Argon-Gold | 1 | 0 | need ≥ 10 trades to settle |

## Aggregate
- **Promoted (⬆)**: 1
- **Demoted (⬇)**: 0
- **Held (flat)**: 5
- **Insufficient data**: 10
- **Total evaluated**: 16
