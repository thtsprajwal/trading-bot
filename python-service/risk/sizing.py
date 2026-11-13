"""Position sizing.  >>> YOU implement this file. <<<"""


def contracts(account: float, risk_pct: float, entry: float, stop: float, point_value: float) -> int:
    """Number of contracts so that hitting the stop loses about risk_pct of the account.

    Formula:
        floor((account * risk_pct / 100) / ((entry - stop) * point_value))

    Example: contracts(10000, 1.0, 113, 107.35, 1.0)
        risk money       = 10000 * 1.0 / 100      = 100
        risk per contract = (113 - 107.35) * 1.0   = 5.65
        100 / 5.65 = 17.69...  -> floor -> 17

    Always rounds DOWN (never risk more than allowed). Returns an int.
    """
    # TODO: decide what to do if entry <= stop (no risk per contract -> divide by zero)
    # TODO: compute the formula (hint: math.floor, or int() for positive numbers)
    raise NotImplementedError("TODO: implement risk.sizing.contracts")
