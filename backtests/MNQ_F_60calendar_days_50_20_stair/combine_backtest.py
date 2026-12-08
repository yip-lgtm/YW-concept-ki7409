#!/usr/bin/env python3
"""Combine the 50/20-Pullback and Stair-Pattern trade streams.

Inputs are the same-window OHLCV CSV and per-strategy trade CSV from the
repository's backtest. One independent MNQ contract is assigned per signal;
overlapping lots are retained and not netted.
"""
import argparse
import json
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

TARGETS = {'50-20-Pullback', 'Stair-Pattern'}
MULTIPLIER = 2.0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bars', required=True, type=Path, help='5m OHLCV CSV for the same backtest window')
    parser.add_argument('--trades', required=True, type=Path, help='trade log CSV from yw_backtest.py instrumentation')
    parser.add_argument('--out-dir', type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)

    bars = pd.read_csv(args.bars, index_col=0)
    bars.index = pd.to_datetime(bars.index, utc=True).tz_convert('America/New_York')
    trades = pd.read_csv(args.trades)
    trades = trades[trades['strategy'].isin(TARGETS)].copy()
    trades['entry_idx'] = trades['bar_index'].astype(int)
    trades['exit_idx'] = trades['entry_idx'] + trades['bars_held'].astype(int)
    trades['entry_time_parsed'] = pd.to_datetime(trades['entry_time'], utc=True).dt.tz_convert('America/New_York')
    assert (trades['entry_idx'] >= 0).all() and (trades['exit_idx'] < len(bars)).all()
    for _, t in trades.iterrows():
        assert bars.index[int(t.entry_idx)] == t.entry_time_parsed, (t.entry_time, bars.index[int(t.entry_idx)])

    # A separate one-contract lot for every signal preserves the standalone backtest.
    by_entry = {int(i): g for i, g in trades.groupby('entry_idx')}
    active, realized, rows = [], 0.0, []
    for i, (ts, bar) in enumerate(bars.iterrows()):
        remaining = []
        for t in active:
            if i >= t['exit_idx']:
                realized += float(t['gross_pnl_points'])
            else:
                remaining.append(t)
        active = remaining
        if i in by_entry:
            for _, t in by_entry[i].iterrows():
                active.append({
                    'direction': t['direction'], 'entry_price': float(t['entry_price']),
                    'gross_pnl_points': float(t['gross_pnl_points']),
                    'exit_idx': int(t['exit_idx']),
                })
        unrealized = sum(
            (1 if t['direction'] == 'long' else -1) * (float(bar['Close']) - t['entry_price'])
            for t in active
        )
        rows.append({
            'timestamp': ts, 'realized_points': realized,
            'unrealized_points': unrealized, 'equity_points': realized + unrealized,
            'equity_usd': (realized + unrealized) * MULTIPLIER,
            'open_contracts': len(active),
        })

    curve = pd.DataFrame(rows).set_index('timestamp')
    curve['peak_points'] = curve['equity_points'].cummax().clip(lower=0)
    curve['drawdown_points'] = curve['equity_points'] - curve['peak_points']
    curve['drawdown_usd'] = curve['drawdown_points'] * MULTIPLIER
    curve['realized_peak_points'] = curve['realized_points'].cummax().clip(lower=0)
    curve['realized_drawdown_points'] = curve['realized_points'] - curve['realized_peak_points']
    curve.to_csv(args.out_dir / 'combined_equity_curve.csv')

    trades['gross_pnl_usd_1_contract'] = trades['gross_pnl_points'] * MULTIPLIER
    trades.to_csv(args.out_dir / 'combined_trades.csv', index=False)
    max_dd_idx = curve['drawdown_points'].idxmin()
    all_pnl = trades['gross_pnl_points']
    wins, losses = all_pnl[all_pnl > 0].sum(), abs(all_pnl[all_pnl <= 0].sum())
    summary = {
        'source': 'Yahoo Finance via yfinance; same-window MNQ=F 5m extracts from prior backtest',
        'strategies': sorted(TARGETS),
        'position_rule': 'One MNQ contract per signal; overlapping positions allowed and not netted; each trade is an independent lot.',
        'equity_method': 'Bar-close mark-to-market for open trades; exit PnL realized at original simulator exit bar; same-bar SL/TP assumes SL first.',
        'initial_capital': 'not specified; results reported as cumulative PnL, not percentage return',
        'costs': 'Excluded: commissions, exchange fees, spread, slippage, roll and financing/margin costs.',
        'contract_multiplier_usd_per_point': MULTIPLIER,
        'trade_count': int(len(trades)),
        'trade_count_50_20': int((trades.strategy == '50-20-Pullback').sum()),
        'trade_count_stair': int((trades.strategy == 'Stair-Pattern').sum()),
        'combined_gross_pnl_points': round(float(all_pnl.sum()), 2),
        'combined_gross_pnl_usd': round(float(all_pnl.sum() * MULTIPLIER), 2),
        'combined_win_rate_pct': round(float((all_pnl > 0).mean() * 100), 2),
        'combined_profit_factor': round(float(wins / losses), 4),
        'max_mark_to_market_drawdown_points': round(float(curve.drawdown_points.min()), 2),
        'max_mark_to_market_drawdown_usd': round(float(curve.drawdown_usd.min()), 2),
        'mark_to_market_peak_time': str(curve['equity_points'].idxmax()),
        'max_drawdown_trough_time': str(max_dd_idx),
        'max_drawdown_peak_before_trough_time': str(curve.loc[:max_dd_idx, 'equity_points'].idxmax()),
        'max_realized_only_drawdown_points': round(float(curve.realized_drawdown_points.min()), 2),
        'max_realized_only_drawdown_usd': round(float(curve.realized_drawdown_points.min() * MULTIPLIER), 2),
        'max_concurrent_contracts': int(curve.open_contracts.max()),
        'max_position_time': str(curve.open_contracts.idxmax()),
        'end_equity_points': round(float(curve.equity_points.iloc[-1]), 2),
        'end_equity_usd': round(float(curve.equity_usd.iloc[-1]), 2),
    }
    assert abs(summary['end_equity_points'] - float(all_pnl.sum())) < 1e-8
    (args.out_dir / 'combined_metrics.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2))

    fig, ax = plt.subplots(figsize=(13, 6.6), dpi=160)
    ax.plot(curve.index, curve['equity_usd'], color='#1677b8', linewidth=1.35, label='Combined equity (gross, USD)')
    ax.axhline(0, color='#687385', linewidth=0.8)
    ax.fill_between(curve.index, curve['equity_usd'], 0, where=curve['equity_usd'] >= 0, color='#2a9d8f', alpha=0.12)
    ax.fill_between(curve.index, curve['equity_usd'], 0, where=curve['equity_usd'] < 0, color='#e76f51', alpha=0.10)
    ax.set_title('MNQ 50/20-Pullback + Stair-Pattern | 60-day combined equity')
    ax.set_ylabel('Cumulative gross P&L (USD, 1 MNQ per signal)')
    ax.set_xlabel('Time (America/New_York)')
    ax.xaxis.set_major_locator(mdates.WeekdayLocator(interval=1))
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %d', tz=curve.index.tz))
    ax.grid(True, color='#d9e1ea', linewidth=0.6, alpha=0.8)
    ax.legend(loc='upper left', frameon=False)
    fig.text(0.01, 0.01, 'Bar-close mark-to-market; overlapping independent lots; gross of fees/slippage. Not a capital-normalized return.', fontsize=8, color='#4b5563')
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(args.out_dir / 'combined_equity_curve.png', bbox_inches='tight')
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
