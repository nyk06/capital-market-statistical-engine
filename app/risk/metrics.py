import numpy as np
import pandas as pd


def max_drawdown(prices: pd.Series) -> float:
    p = pd.Series(prices, dtype="float64").dropna()
    if p.empty:
        raise ValueError("max_drawdown requires non-empty prices")
    running_max = p.cummax()
    drawdowns = p / running_max - 1.0
    return float(drawdowns.min())


def drawdown_duration(prices: pd.Series) -> int:
    p = pd.Series(prices, dtype="float64").dropna()
    if p.empty:
        raise ValueError("drawdown_duration requires non-empty prices")
    running_max = p.cummax()
    underwater = p < running_max
    max_duration = current = 0
    for is_underwater in underwater:
        if is_underwater:
            current += 1
            max_duration = max(max_duration, current)
        else:
            current = 0
    return int(max_duration)


def historical_var(returns: pd.Series, alpha: float = 0.05) -> float:
    r = pd.Series(returns, dtype="float64").dropna()
    if r.empty:
        raise ValueError("VaR requires non-empty returns")
    return float(r.quantile(alpha))


def historical_cvar(returns: pd.Series, alpha: float = 0.05) -> float:
    r = pd.Series(returns, dtype="float64").dropna()
    if r.empty:
        raise ValueError("CVaR requires non-empty returns")
    var = historical_var(r, alpha)
    tail = r[r <= var]
    return float(tail.mean()) if not tail.empty else var


def annualized_sharpe(returns: pd.Series, risk_free_daily: float = 0.0, periods: int = 252) -> float:
    r = pd.Series(returns, dtype="float64").dropna() - risk_free_daily
    if len(r) < 2 or r.std(ddof=1) == 0:
        return 0.0
    return float((r.mean() / r.std(ddof=1)) * np.sqrt(periods))


def downside_deviation(returns: pd.Series, threshold: float = 0.0, periods: int = 252) -> float:
    r = pd.Series(returns, dtype="float64").dropna()
    if r.empty:
        raise ValueError("downside_deviation requires non-empty returns")
    downside = np.minimum(r - threshold, 0.0)
    return float(np.sqrt(np.mean(downside**2)) * np.sqrt(periods))


def annualized_sortino(returns: pd.Series, threshold: float = 0.0, periods: int = 252) -> float:
    r = pd.Series(returns, dtype="float64").dropna()
    dd = downside_deviation(r, threshold, periods)
    if dd == 0:
        return 0.0
    excess_ann = float((r.mean() - threshold) * periods)
    return excess_ann / dd


def ulcer_index(prices: pd.Series) -> float:
    p = pd.Series(prices, dtype="float64").dropna()
    if p.empty:
        raise ValueError("ulcer_index requires non-empty prices")
    drawdown_pct = (p / p.cummax() - 1.0) * 100
    return float(np.sqrt(np.mean(drawdown_pct**2)))


def gap_risk_proxy(returns: pd.Series, threshold: float = -0.05) -> float:
    r = pd.Series(returns, dtype="float64").dropna()
    if r.empty:
        raise ValueError("gap_risk_proxy requires non-empty returns")
    return float((r <= threshold).mean())


def liquidity_risk_proxy(dollar_volume: pd.Series, floor: float) -> float:
    dv = pd.Series(dollar_volume, dtype="float64").dropna()
    if dv.empty:
        raise ValueError("liquidity_risk_proxy requires non-empty dollar_volume")
    if floor <= 0:
        raise ValueError("floor must be positive")
    return float((dv < floor).mean())
