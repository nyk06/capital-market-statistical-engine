import numpy as np
import pandas as pd


def sma(prices: pd.Series, window: int) -> pd.Series:
    return pd.Series(prices, dtype="float64").rolling(window).mean()


def ema(prices: pd.Series, span: int) -> pd.Series:
    return pd.Series(prices, dtype="float64").ewm(span=span, adjust=False).mean()


def distance_to_average(prices: pd.Series, average: pd.Series) -> pd.Series:
    return pd.Series(prices, dtype="float64") / pd.Series(average, dtype="float64") - 1.0


def volume_zscore(volume: pd.Series, window: int = 20) -> pd.Series:
    v = pd.Series(volume, dtype="float64")
    rolling_mean = v.rolling(window).mean()
    rolling_std = v.rolling(window).std(ddof=1)
    return (v - rolling_mean) / rolling_std.replace(0, np.nan)


def atr(high: pd.Series, low: pd.Series, close: pd.Series, window: int = 14) -> pd.Series:
    h = pd.Series(high, dtype="float64")
    low_series = pd.Series(low, dtype="float64")
    c = pd.Series(close, dtype="float64")
    prev_close = c.shift(1)
    true_range = pd.concat(
        [(h - low_series), (h - prev_close).abs(), (low_series - prev_close).abs()],
        axis=1,
    ).max(axis=1)
    return true_range.rolling(window).mean()


def average_dollar_volume(close: pd.Series, volume: pd.Series, window: int = 20) -> pd.Series:
    return (pd.Series(close, dtype="float64") * pd.Series(volume, dtype="float64")).rolling(window).mean()
