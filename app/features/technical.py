import numpy as np
import pandas as pd


def _positive_window(window: int) -> None:
    if window <= 0:
        raise ValueError("window must be positive")


def sma(prices: pd.Series, window: int) -> pd.Series:
    _positive_window(window)
    return pd.Series(prices, dtype="float64").rolling(window).mean()


def ema(prices: pd.Series, span: int) -> pd.Series:
    if span <= 0:
        raise ValueError("span must be positive")
    return pd.Series(prices, dtype="float64").ewm(span=span, adjust=False).mean()


def distance_to_average(prices: pd.Series, average: pd.Series) -> pd.Series:
    aligned = pd.concat([pd.Series(prices, dtype="float64"), pd.Series(average, dtype="float64")], axis=1).dropna()
    if aligned.empty:
        raise ValueError("prices and average must overlap")
    if (aligned.iloc[:, 1] == 0).any():
        raise ValueError("average must not contain zero values")
    return aligned.iloc[:, 0] / aligned.iloc[:, 1] - 1.0


def rolling_volatility(returns: pd.Series, window: int = 20, annualization: int = 252) -> pd.Series:
    _positive_window(window)
    if annualization <= 0:
        raise ValueError("annualization must be positive")
    r = pd.Series(returns, dtype="float64")
    if r.empty:
        raise ValueError("returns must contain at least one observation")
    return r.rolling(window).std(ddof=1) * np.sqrt(annualization)


def volume_zscore(volume: pd.Series, window: int = 20) -> pd.Series:
    _positive_window(window)
    v = pd.Series(volume, dtype="float64")
    if v.empty:
        raise ValueError("volume must contain at least one observation")
    rolling_mean = v.rolling(window).mean()
    rolling_std = v.rolling(window).std(ddof=1)
    return (v - rolling_mean) / rolling_std.replace(0, np.nan)


def atr(high: pd.Series, low: pd.Series, close: pd.Series, window: int = 14) -> pd.Series:
    _positive_window(window)
    h = pd.Series(high, dtype="float64")
    low_series = pd.Series(low, dtype="float64")
    c = pd.Series(close, dtype="float64")
    if len({len(h), len(low_series), len(c)}) != 1:
        raise ValueError("high, low, and close must have equal length")
    prev_close = c.shift(1)
    true_range = pd.concat(
        [(h - low_series), (h - prev_close).abs(), (low_series - prev_close).abs()],
        axis=1,
    ).max(axis=1)
    return true_range.rolling(window).mean()


def average_dollar_volume(close: pd.Series, volume: pd.Series, window: int = 20) -> pd.Series:
    _positive_window(window)
    return (pd.Series(close, dtype="float64") * pd.Series(volume, dtype="float64")).rolling(window).mean()


def liquidity_score(close: pd.Series, volume: pd.Series, window: int = 20) -> pd.Series:
    dollar_volume = average_dollar_volume(close, volume, window)
    if dollar_volume.dropna().empty:
        return pd.Series(np.nan, index=dollar_volume.index, dtype="float64")
    reference = dollar_volume.dropna().median()
    if reference <= 0:
        raise ValueError("median dollar volume must be positive")
    return (dollar_volume / reference).clip(lower=0.0, upper=1.0)
