# Daily Settlement — 2026-12-22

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
- `TTrades-L13`: PF>1.0, WR>45%, RR>1.0, n≥10
- `TTrades-L14`: PF>1.2, WR>60%, RR>1.0, n≥10
- `Two-Yang`: PF>1.0, WR>40%, RR>1.0, n≥10

## Promoted (0 agents) ⬆
| Agent | Old → New | n | PF | WR | RR | Reason |
|-------|-----------|---|-----|-----|-----|--------|

## Demoted (0 agents) ⬇
| Agent | Old → New | n | PF | WR | RR | Reason |
|-------|-----------|---|-----|-----|-----|--------|

## Held (n≥10, mixed signals — stays flat) (6 agents)
| Agent | Level | n | PF | WR | RR | Why not promoted / demoted |
|-------|-------|---|-----|-----|-----|----------------------------|
| Two-Yang | 7 | 23 | 3.10 | 43.5% | 4.03 | NOT promoted: WR 43.5% ≤ 50.0% | NOT demoted: PF 3.10 > 1.0; RR 4.03 > 1.0 |
| Stair | 7 | 25 | 1.11 | 32.0% | 2.37 | NOT promoted: WR 32.0% ≤ 50.0% | NOT demoted: PF 1.11 > 1.0; RR 2.37 > 1.0 |
| B1-3in1 | 1 | 15 | 6.97 | 60.0% | 4.65 | NOT promoted: — | NOT demoted: PF 6.97 > 1.0; WR 60.0% > 50.0%; RR 4.65 > 1.0; at min_level |
| CRT | 19 | 16 | 1.25 | 37.5% | 2.08 | NOT promoted: WR 37.5% ≤ 50.0% | NOT demoted: PF 1.25 > 1.0; RR 2.08 > 1.0 |
| OCS-BTC-5m | 6 | 50 | 1.25 | 42.0% | 1.72 | NOT promoted: WR 42.0% ≤ 50.0% | NOT demoted: PF 1.25 > 1.0; RR 1.72 > 1.0 |
| TTrades-L13 | 6 | 17 | 1.13 | 41.2% | 1.62 | NOT promoted: WR 41.2% ≤ 50.0% | NOT demoted: PF 1.13 > 1.0; RR 1.62 > 1.0 |

## Insufficient data (n<10) (10 agents)
| Agent | Level | n | Note |
|-------|-------|---|------|
| H-Pattern | 6 | 9 | need ≥ 10 trades to settle |
| 3-Pushes | 2 | 0 | need ≥ 10 trades to settle |
| RSI-Div | 2 | 3 | need ≥ 10 trades to settle |
| 50-20-Pullback | 2 | 0 | need ≥ 10 trades to settle |
| B1 | 1 | 1 | need ≥ 10 trades to settle |
| Kell-Cycle | 1 | 0 | need ≥ 10 trades to settle |
| TTrades-Fractal | 2 | 0 | need ≥ 10 trades to settle |
| TTrades-L12 | 2 | 8 | need ≥ 10 trades to settle |
| TTrades-L14 | 2 | 8 | need ≥ 10 trades to settle |
| Argon-Gold | 1 | 0 | need ≥ 10 trades to settle |

## Aggregate
- **Promoted (⬆)**: 0
- **Demoted (⬇)**: 0
- **Held (flat)**: 6
- **Insufficient data**: 10
- **Total evaluated**: 16
