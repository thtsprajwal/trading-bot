"""Sizing test. Fails (NotImplementedError) until you implement risk/sizing.py."""

from risk.sizing import contracts


def test_contracts_example():
    # risk money        = 10000 * 1.0 / 100     = 100
    # risk per contract = (113 - 107.35) * 1.0  = 5.65
    # 100 / 5.65 = 17.699...  -> floor -> 17
    result = contracts(10000, 1.0, 113, 107.35, 1.0)
    assert result == 17
    assert isinstance(result, int)
