# Daily Settlement — 2026-12-19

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
- `OCS-BTC-5m`: PF>0.85, WR>32%, RR>1.4, n≥10
- `RSI-Div`: PF>1.0, WR>50%, RR>1.0, n≥5
- `Stair`: PF>1.0, WR>45%, RR>1.0, n≥10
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

## Held (n≥10, mixed signals — stays flat) (7 agents)
| Agent | Level | n | PF | WR | RR | Why not promoted / demoted |
|-------|-------|---|-----|-----|-----|----------------------------|
| H-Pattern | 6 | 10 | 1.23 | 40.0% | 1.85 | NOT promoted: WR 40.0% ≤ 50.0% | NOT demoted: PF 1.23 > 1.0; RR 1.85 > 1.0 |
| Two-Yang | 7 | 27 | 2.17 | 37.0% | 3.69 | NOT promoted: WR 37.0% ≤ 50.0% | NOT demoted: PF 2.17 > 1.0; RR 3.69 > 1.0 |
| Stair | 7 | 27 | 1.30 | 37.0% | 2.22 | NOT promoted: WR 37.0% ≤ 50.0% | NOT demoted: PF 1.30 > 1.0; RR 2.22 > 1.0 |
| B1-3in1 | 1 | 15 | 6.97 | 60.0% | 4.65 | NOT promoted: — | NOT demoted: PF 6.97 > 1.0; WR 60.0% > 50.0%; RR 4.65 > 1.0; at min_level |
| CRT | 19 | 23 | 1.05 | 34.8% | 1.96 | NOT promoted: WR 34.8% ≤ 50.0% | NOT demoted: PF 1.05 > 1.0; RR 1.96 > 1.0 |
| OCS-BTC-5m | 6 | 30 | 0.94 | 36.7% | 1.62 | NOT promoted: PF 0.94 ≤ 1.0; WR 36.7% ≤ 50.0% | NOT demoted: RR 1.62 > 1.0 |
| TTrades-L13 | 6 | 18 | 2.02 | 55.6% | 1.62 | NOT promoted: — | NOT demoted: PF 2.02 > 1.0; WR 55.6% > 50.0%; RR 1.62 > 1.0 |

## Insufficient data (n<10) (9 agents)
| Agent | Level | n | Note |
|-------|-------|---|------|
| 3-Pushes | 2 | 0 | need ≥ 10 trades to settle |
| RSI-Div | 2 | 3 | need ≥ 10 trades to settle |
| 50-20-Pullback | 2 | 0 | need ≥ 10 trades to settle |
| B1 | 1 | 2 | need ≥ 10 trades to settle |
| Kell-Cycle | 1 | 0 | need ≥ 10 trades to settle |
| TTrades-Fractal | 2 | 0 | need ≥ 10 trades to settle |
| TTrades-L12 | 1 | 4 | need ≥ 10 trades to settle |
| TTrades-L14 | 2 | 2 | need ≥ 10 trades to settle |
| Argon-Gold | 1 | 0 | need ≥ 10 trades to settle |

## Aggregate
- **Promoted (⬆)**: 0
- **Demoted (⬇)**: 0
- **Held (flat)**: 7
- **Insufficient data**: 9
- **Total evaluated**: 16
