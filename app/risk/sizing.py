def risk_budget_position_size(account_value: float, risk_per_trade: float, entry: float, stop: float) -> float:
    if account_value <= 0:
        raise ValueError("account_value must be positive")
    if not (0 < risk_per_trade <= 0.05):
        raise ValueError("risk_per_trade should be between 0 and 5%")
    risk_per_share = abs(entry - stop)
    if risk_per_share <= 0:
        raise ValueError("entry and stop must differ")
    return float((account_value * risk_per_trade) / risk_per_share)


def liquidity_capped_size(raw_shares: float, average_daily_volume: float, max_adv_fraction: float = 0.05) -> float:
    if raw_shares < 0:
        raise ValueError("raw_shares cannot be negative")
    if average_daily_volume < 0:
        raise ValueError("average_daily_volume cannot be negative")
    if not (0 < max_adv_fraction <= 1):
        raise ValueError("max_adv_fraction must be between 0 and 1")
    return float(min(raw_shares, average_daily_volume * max_adv_fraction))
