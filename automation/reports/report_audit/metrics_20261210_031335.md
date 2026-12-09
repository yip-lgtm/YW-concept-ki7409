# Report audit - metrics faithfulness

Every published number recomputed from the trade logs and compared with the number on the page.

**11 red** - 13 amber - 21 ok

red = the recomputed value disagrees with the reported value.
amber = a number with no data file to check it against.

## Red - does not add up

| Family | Subject | Check | Expected | Reported |
|---|---|---|---|---|
| ranking_daily | CRT (crt) | row metrics | a prefix reproducing n_trades=114, wins=47, losses=67, win_rate=0.4123, profit_factor=1.587, total_R=31.72, total_pnl_usd=3172.0, rr_ratio=2.263 | no prefix of the trade log reproduces this row |
| ranking_daily | Stair Pattern (stair-pattern) | row metrics | a prefix reproducing n_trades=22, wins=8, losses=14, win_rate=0.3636, profit_factor=0.925, total_R=-1.056, total_pnl_usd=-105.6, rr_ratio=1.618 | no prefix of the trade log reproduces this row |
| ranking_daily | 兩陽夾一陰 (two-yang) | row metrics | a prefix reproducing n_trades=25, wins=1, losses=24, win_rate=0.04, profit_factor=0.085, total_R=-17.382, total_pnl_usd=-1738.2, rr_ratio=2.044 | no prefix of the trade log reproduces this row |
| ranking_daily | TTrades L13 (ttrades-l13) | row metrics | a prefix reproducing n_trades=14, wins=12, losses=2, win_rate=0.8571, profit_factor=9.708, total_R=17.416, total_pnl_usd=4798.65, rr_ratio=1.618 | no prefix of the trade log reproduces this row |
| ranking_daily | OCS BTC 5m (ocs-btc) | row metrics | a prefix reproducing n_trades=19, wins=6, losses=13, win_rate=0.3158, profit_factor=0.747, total_R=-3.292, total_pnl_usd=-1351.96, rr_ratio=1.618 | no prefix of the trade log reproduces this row |
| rl_iteration | rl arm | arm metrics | the canonical dollar result | the stored pnl_usd figure |
| rl_iteration | control arm | arm metrics | the canonical dollar result | the stored pnl_usd figure |
| weight_optimization | B1 | row metrics | the canonical dollar result | the stored pnl_usd figure |
| weight_optimization | B1-3in1 | row metrics | the canonical dollar result | the stored pnl_usd figure |
| weight_optimization | RSI-Div | row metrics | the canonical dollar result | the stored pnl_usd figure |
| weight_optimization | Two-Yang | row metrics | the canonical dollar result | the stored pnl_usd figure |

- **CRT (crt)** - the numbers cannot be produced from the trade log at all
- **Stair Pattern (stair-pattern)** - the numbers cannot be produced from the trade log at all
- **兩陽夾一陰 (two-yang)** - the numbers cannot be produced from the trade log at all
- **TTrades L13 (ttrades-l13)** - the numbers cannot be produced from the trade log at all
- **OCS BTC 5m (ocs-btc)** - the numbers cannot be produced from the trade log at all
- **rl arm** - the report sums the stored pnl_usd field, which for trades closed before the sizing fix was the bare price difference rather than dollars
- **control arm** - the report sums the stored pnl_usd field, which for trades closed before the sizing fix was the bare price difference rather than dollars
- **B1** - the report sums the stored pnl_usd field. Trades closed before the sizing fix recorded the bare price difference there, which was dollars only on BTC-USD, so the published dollar figure is not the dollar result.
- **B1-3in1** - the report sums the stored pnl_usd field. Trades closed before the sizing fix recorded the bare price difference there, which was dollars only on BTC-USD, so the published dollar figure is not the dollar result.
- **RSI-Div** - the report sums the stored pnl_usd field. Trades closed before the sizing fix recorded the bare price difference there, which was dollars only on BTC-USD, so the published dollar figure is not the dollar result.
- **Two-Yang** - the report sums the stored pnl_usd field. Trades closed before the sizing fix recorded the bare price difference there, which was dollars only on BTC-USD, so the published dollar figure is not the dollar result.

## Amber - cannot be verified

| Family | Subject | Check | Expected | Reported |
|---|---|---|---|---|
| weight_optimization | 3-Pushes | row metrics | a window reproducing n_trades=11, win_rate=0.6364, profit_factor=2.832, total_R=7.326, total_pnl_usd=30.22 | no prefix reproduces this row |
| weight_optimization | 50-20-Pullback | row metrics | a window reproducing n_trades=92, win_rate=0.3696, profit_factor=0.948, total_R=-2.988, total_pnl_usd=-739.26 | no prefix reproduces this row |
| weight_optimization | CRT | row metrics | a window reproducing n_trades=40, win_rate=0.425, profit_factor=1.196, total_R=4.506, total_pnl_usd=229.89 | no prefix reproduces this row |
| weight_optimization | Kell-Cycle | row metrics | a window reproducing n_trades=2, win_rate=0.0, profit_factor=0.0, total_R=-2.0, total_pnl_usd=-17.48 | no prefix reproduces this row |
| weight_optimization | Stair | row metrics | a window reproducing n_trades=26, win_rate=0.4615, profit_factor=1.387, total_R=5.416, total_pnl_usd=208.39 | no prefix reproduces this row |
| backtest_provenance | h-pattern | derivable from a data file | no source | 46 trades |
| backtest_provenance | 3-pushes | derivable from a data file | no source | 85 trades |
| backtest_provenance | two-yang | derivable from a data file | no source | 32 trades |
| backtest_provenance | rsi-div | derivable from a data file | no source | 120 trades |
| backtest_provenance | 50-20-pullback | derivable from a data file | no source | 571 trades |
| backtest_provenance | stair-pattern | derivable from a data file | no source | 383 trades |
| backtest_provenance | crt | derivable from a data file | no source | 78 trades |
| backtest_provenance | kell-cycle | derivable from a data file | no source | 500 trades |

- **3-Pushes** - the report has no reliable generation time, so this number cannot be checked either way
- **50-20-Pullback** - the report has no reliable generation time, so this number cannot be checked either way
- **CRT** - the report has no reliable generation time, so this number cannot be checked either way
- **Kell-Cycle** - the report has no reliable generation time, so this number cannot be checked either way
- **Stair** - the report has no reliable generation time, so this number cannot be checked either way
- **h-pattern** - the backtest row is a literal in strategy_ranking.py, not a result computed from any trade log
- **3-pushes** - the backtest row is a literal in strategy_ranking.py, not a result computed from any trade log
- **two-yang** - the backtest row is a literal in strategy_ranking.py, not a result computed from any trade log
- **rsi-div** - the backtest row is a literal in strategy_ranking.py, not a result computed from any trade log
- **50-20-pullback** - the backtest row is a literal in strategy_ranking.py, not a result computed from any trade log
- **stair-pattern** - the backtest row is a literal in strategy_ranking.py, not a result computed from any trade log
- **crt** - the backtest row is a literal in strategy_ranking.py, not a result computed from any trade log
- **kell-cycle** - the backtest row is a literal in strategy_ranking.py, not a result computed from any trade log

## Verified

- B1-3in1 M2K=F: row metrics
- OCS-BTC-5m BTC-USD: row metrics
- Two-Yang M2K=F: row metrics
- H-Pattern BTC-USD: row metrics
- CRT MGC=F: row metrics
- Stair MGC=F: row metrics
- TTrades Fractal (ttrades-fractal): row metrics
- B1 战法 (BTC) (b1-btc): row metrics
- B1 战法 3合1 (MNQ+MGC+BTC) (b1-3in1): row metrics
- H-Pattern (h-pattern): row metrics
- 3-Pushes (3-pushes): row metrics
- RSI Divergence (rsi-div): row metrics
- 50/20 Pullback (50-20-pullback): row metrics
- Kell Cycle (kell-cycle): row metrics
- B1 战法 (MNQ) (b1-mnq): row metrics
- B1 战法 (MGC) (b1-mgc): row metrics
- TTrades L12 (ttrades-l12): row metrics
- TTrades L14 (ttrades-l14): row metrics
- Argon Gold SOP (argon-gold): row metrics
- H-Pattern: row metrics
- TTrades-Fractal: row metrics
