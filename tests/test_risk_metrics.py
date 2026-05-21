import pandas as pd

from app.risk.metrics import (
    annualized_sharpe,
    annualized_sortino,
    drawdown_duration,
    historical_cvar,
    historical_var,
    max_drawdown,
    ulcer_index,
)


def test_max_drawdown():
    prices = pd.Series([100, 120, 90, 110])
    assert round(max_drawdown(prices), 4) == -0.25


def test_var_cvar():
    returns = pd.Series([0.01, 0.02, -0.05, -0.02, 0.03])
    assert historical_var(returns, 0.2) <= 0
    assert historical_cvar(returns, 0.2) <= historical_var(returns, 0.2)


def test_drawdown_duration_and_ulcer():
    prices = pd.Series([100, 120, 90, 80, 130])
    assert drawdown_duration(prices) == 2
    assert ulcer_index(prices) > 0


def test_sharpe_sortino_no_crash():
    returns = pd.Series([0.01, -0.01, 0.02, -0.005])
    assert isinstance(annualized_sharpe(returns), float)
    assert isinstance(annualized_sortino(returns), float)
