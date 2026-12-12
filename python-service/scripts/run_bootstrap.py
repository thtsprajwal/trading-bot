"""Bootstrap the saved breakout trades. Run scripts/run_backtest.py first."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd

from stats.bootstrap import bootstrap

trades_file = Path(__file__).resolve().parent.parent / "results" / "breakout_1D_trades.csv"
trades = pd.read_csv(trades_file)
r_values = trades["r_multiple"].tolist()

print(f"Real result: {len(r_values)} trades, total {sum(r_values):.2f}R")

result = bootstrap(r_values)

print()
print("===== BOOTSTRAP (10,000 re-deals) =====")
print(f"Profitable in:   {result['pct_profitable']:.1f}% of re-deals")
print(f"Bad case (5%):   {result['worst_5pct_total_r']:.2f}R")
print(f"Typical:         {result['median_total_r']:.2f}R")
print(f"Good case (95%): {result['best_5pct_total_r']:.2f}R")