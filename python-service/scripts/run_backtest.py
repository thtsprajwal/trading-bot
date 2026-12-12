"""Run the breakout strategy on 12 years of daily NQ data and print the results."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd

from backtester.engine import run
from data.loader import load_candles
from strategies.breakout import signal

# 1. Load the real data
candles = load_candles("1D")
print(f"Loaded {len(candles)} daily candles: {candles['time'].iloc[0].date()} -> {candles['time'].iloc[-1].date()}")

# 2. Run the engine with the breakout strategy
trades = run(candles, signal)

# 3. Turn the list of trades into a table and print it
table = pd.DataFrame(trades)
columns = ["entry_time", "entry_price", "exit_time", "exit_price", "exit_reason", "r_multiple"]
print()
print(table[columns].to_string(float_format="%.2f"))

# 4. Summary
wins = (table["pnl_points"] > 0).sum()
print()
print("===== SUMMARY =====")
print(f"Trades:       {len(table)}")
print(f"Exit reasons: {table['exit_reason'].value_counts().to_dict()}")
print(f"Win rate:     {wins / len(table) * 100:.1f}%")
print(f"Average R:    {table['r_multiple'].mean():.2f}")
print(f"Total R:      {table['r_multiple'].sum():.2f}")

# 5. Save the trades for later (bootstrap, dashboard)
out_dir = Path(__file__).resolve().parent.parent / "results"
out_dir.mkdir(exist_ok=True)
table.to_csv(out_dir / "breakout_1D_trades.csv", index=False)
print(f"\nSaved trades to {out_dir / 'breakout_1D_trades.csv'}")