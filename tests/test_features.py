import pandas as pd

from app.features.returns import log_returns, rolling_return, simple_returns
from app.features.technical import atr, volume_zscore


def test_returns():
    prices = pd.Series([100, 110, 121])
    assert round(simple_returns(prices).iloc[-1], 4) == 0.1
    assert round(rolling_return(prices, 2).iloc[-1], 4) == 0.21
    assert log_returns(prices).notna().sum() == 2


def test_volume_zscore_and_atr():
    volume = pd.Series(range(1, 31))
    assert volume_zscore(volume, 20).notna().sum() > 0
    high = pd.Series([11, 12, 13, 14, 15] * 6)
    low = pd.Series([9, 10, 11, 12, 13] * 6)
    close = pd.Series([10, 11, 12, 13, 14] * 6)
    assert atr(high, low, close, 14).notna().sum() > 0
