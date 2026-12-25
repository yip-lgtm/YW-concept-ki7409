# Daily Settlement — 2026-12-25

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

## Held (n≥10, mixed signals — stays flat) (5 agents)
| Agent | Level | n | PF | WR | RR | Why not promoted / demoted |
|-------|-------|---|-----|-----|-----|----------------------------|
| Two-Yang | 7 | 22 | 2.39 | 40.9% | 3.45 | NOT promoted: WR 40.9% ≤ 50.0% | NOT demoted: PF 2.39 > 1.0; RR 3.45 > 1.0 |
| Stair | 7 | 19 | 0.86 | 26.3% | 2.42 | NOT promoted: PF 0.86 ≤ 1.0; WR 26.3% ≤ 50.0% | NOT demoted: RR 2.42 > 1.0 |
| B1-3in1 | 1 | 14 | 5.04 | 50.0% | 5.04 | NOT promoted: WR 50.0% ≤ 50.0% | NOT demoted: PF 5.04 > 1.0; RR 5.04 > 1.0; at min_level |
| OCS-BTC-5m | 8 | 58 | 1.18 | 37.9% | 1.93 | NOT promoted: WR 37.9% ≤ 50.0% | NOT demoted: PF 1.18 > 1.0; RR 1.93 > 1.0 |
| TTrades-L13 | 6 | 21 | 1.47 | 47.6% | 1.62 | NOT promoted: WR 47.6% ≤ 50.0% | NOT demoted: PF 1.47 > 1.0; RR 1.62 > 1.0 |

## Insufficient data (n<10) (11 agents)
| Agent | Level | n | Note |
|-------|-------|---|------|
| H-Pattern | 6 | 5 | need ≥ 10 trades to settle |
| 3-Pushes | 2 | 0 | need ≥ 10 trades to settle |
| RSI-Div | 2 | 1 | need ≥ 10 trades to settle |
| 50-20-Pullback | 2 | 0 | need ≥ 10 trades to settle |
| B1 | 1 | 0 | need ≥ 10 trades to settle |
| Kell-Cycle | 1 | 0 | need ≥ 10 trades to settle |
| CRT | 19 | 4 | need ≥ 10 trades to settle |
| TTrades-Fractal | 2 | 0 | need ≥ 10 trades to settle |
| TTrades-L12 | 2 | 6 | need ≥ 10 trades to settle |
| TTrades-L14 | 2 | 7 | need ≥ 10 trades to settle |
| Argon-Gold | 1 | 1 | need ≥ 10 trades to settle |

## Aggregate
- **Promoted (⬆)**: 0
- **Demoted (⬇)**: 0
- **Held (flat)**: 5
- **Insufficient data**: 11
- **Total evaluated**: 16
