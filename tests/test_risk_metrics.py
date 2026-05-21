import pandas as pd
import pytest

from app.risk.metrics import (
    annualized_sharpe,
    annualized_sortino,
    downside_deviation,
    drawdown_duration,
    gap_risk_proxy,
    historical_cvar,
    historical_var,
    liquidity_risk_proxy,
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


def test_monotonic_series_has_no_drawdown():
    prices = pd.Series([100, 110, 120, 130])
    assert max_drawdown(prices) == 0.0
    assert drawdown_duration(prices) == 0
    assert ulcer_index(prices) == 0.0


def test_empty_series_raise_explicit_errors():
    empty = pd.Series(dtype="float64")
    with pytest.raises(ValueError):
        max_drawdown(empty)
    with pytest.raises(ValueError):
        historical_var(empty)
    with pytest.raises(ValueError):
        historical_cvar(empty)
    with pytest.raises(ValueError):
        downside_deviation(empty)
    with pytest.raises(ValueError):
        gap_risk_proxy(empty)
    with pytest.raises(ValueError):
        liquidity_risk_proxy(empty, floor=1000)


def test_all_positive_returns_sortino_and_downside():
    returns = pd.Series([0.01, 0.02, 0.03])
    assert downside_deviation(returns) == 0.0
    assert annualized_sortino(returns) == 0.0


def test_severe_drawdown_and_risk_proxies():
    prices = pd.Series([100, 150, 60, 55, 120])
    returns = prices.pct_change().dropna()
    assert max_drawdown(prices) < -0.6
    assert drawdown_duration(prices) == 3
    assert gap_risk_proxy(returns, threshold=-0.1) > 0
    assert liquidity_risk_proxy(pd.Series([1000, 5000, 250]), floor=1000) > 0
