"""Bootstrap: was the backtest result skill, or luck?"""

import random


def bootstrap(r_values, simulations=10000, seed=42):
    """Re-deal the same trades many times at random and see how often the total is positive.

    Each simulation picks len(r_values) trades at random from the list
    (the same trade can be picked more than once) and adds up their R.
    """
    rng = random.Random(seed)
    n = len(r_values)
    totals = []

    for _ in range(simulations):
        sample = rng.choices(r_values, k=n)
        totals.append(sum(sample))

    totals.sort()
    profitable = sum(1 for t in totals if t > 0)

    return {
        "simulations": simulations,
        "pct_profitable": profitable / simulations * 100,
        "worst_5pct_total_r": totals[int(simulations * 0.05)],
        "median_total_r": totals[simulations // 2],
        "best_5pct_total_r": totals[int(simulations * 0.95)],
    }