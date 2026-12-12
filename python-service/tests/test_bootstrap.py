"""Bootstrap tests with answers you can work out in your head."""

from stats.bootstrap import bootstrap


def test_all_winners_is_always_profitable():
    # every trade is +2R, so every re-deal adds up to 3 x 2 = +6R
    result = bootstrap([2.0, 2.0, 2.0], simulations=1000)
    assert result["pct_profitable"] == 100
    assert result["median_total_r"] == 6.0


def test_all_losers_is_never_profitable():
    # every trade is -1R, so every re-deal adds up to -3R
    result = bootstrap([-1.0, -1.0, -1.0], simulations=1000)
    assert result["pct_profitable"] == 0


def test_same_seed_gives_same_answer():
    # a fixed seed makes the "random" picks repeatable, like a recorded dice roll
    trades = [2.0, -1.0, 2.0, -1.0, -1.0]
    assert bootstrap(trades, seed=7) == bootstrap(trades, seed=7)