import pandas as pd
import pytest

from app.features.returns import (
    excess_returns,
    log_returns,
    relative_strength,
    rolling_return,
    rolling_returns,
    simple_returns,
)
from app.features.technical import (
    atr,
    distance_to_average,
    ema,
    liquidity_score,
    rolling_volatility,
    sma,
    volume_zscore,
)


def test_returns():
    prices = pd.Series([100, 110, 121])
    assert round(simple_returns(prices).iloc[-1], 4) == 0.1
    assert round(rolling_return(prices, 2).iloc[-1], 4) == 0.21
    assert log_returns(prices).notna().sum() == 2


def test_rolling_returns_default_windows():
    prices = pd.Series(range(100, 400))
    features = rolling_returns(prices)
    assert {"return_5", "return_20", "return_60", "return_120", "return_252"} <= set(features.columns)
    assert features["return_252"].notna().sum() > 0


def test_excess_returns_and_relative_strength():
    asset = pd.Series([100, 110, 121, 130])
    benchmark = pd.Series([100, 105, 110, 115])
    excess = excess_returns(simple_returns(asset), simple_returns(benchmark))
    assert excess.notna().sum() == 3
    rs = relative_strength(asset, benchmark, window=2)
    assert rs.notna().sum() == 2


def test_moving_averages_distance_and_volatility():
    prices = pd.Series(range(1, 31))
    returns = simple_returns(prices).dropna()
    avg = sma(prices, 5)
    assert avg.notna().sum() > 0
    assert ema(prices, 5).notna().sum() == len(prices)
    assert distance_to_average(prices, avg).notna().sum() > 0
    assert rolling_volatility(returns, 5).notna().sum() > 0


def test_volume_zscore_and_atr():
    volume = pd.Series(range(1, 31))
    assert volume_zscore(volume, 20).notna().sum() > 0
    high = pd.Series([11, 12, 13, 14, 15] * 6)
    low = pd.Series([9, 10, 11, 12, 13] * 6)
    close = pd.Series([10, 11, 12, 13, 14] * 6)
    assert atr(high, low, close, 14).notna().sum() > 0


def test_liquidity_score_from_dollar_volume():
    close = pd.Series([10, 11, 12, 13, 14, 15] * 5)
    volume = pd.Series(range(1000, 1030))
    score = liquidity_score(close, volume, 5)
    assert score.dropna().between(0, 1).all()


def test_missing_or_invalid_inputs_raise_explicit_errors():
    with pytest.raises(ValueError, match="prices must contain"):
        simple_returns(pd.Series(dtype="float64"))
    with pytest.raises(ValueError, match="prices must be positive"):
        log_returns(pd.Series([100, 0, 101]))
    with pytest.raises(ValueError, match="must overlap"):
        excess_returns(pd.Series([1.0], index=[0]), pd.Series([1.0], index=[1]))
    with pytest.raises(ValueError, match="equal length"):
        atr(pd.Series([1, 2]), pd.Series([1]), pd.Series([1, 2]))
