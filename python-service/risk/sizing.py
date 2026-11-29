"""Position sizing.  >>> YOU implement this file. <<<"""
import math

def contracts(account: float, risk_pct: float, entry: float, stop: float, point_value: float) -> int:

    if entry <= stop:
        raise ValueError("Entry price must be greater than stop price for a long positiion")

    risk_amount = account * (risk_pct / 100)
    risk_per_contract = (entry - stop) * point_value

    return math.floor(risk_amount / risk_per_contract)
