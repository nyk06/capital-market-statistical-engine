import numpy as np
import pandas as pd

DEFAULT_RETURN_WINDOWS = (5, 20, 60, 120, 252)


def _price_series(prices: pd.Series) -> pd.Series:
    p = pd.Series(prices, dtype="float64")
    if p.empty:
        raise ValueError("prices must contain at least one observation")
    if (p <= 0).any():
        raise ValueError("prices must be positive")
    return p


def simple_returns(prices: pd.Series) -> pd.Series:
    return _price_series(prices).pct_change()


def log_returns(prices: pd.Series) -> pd.Series:
    p = _price_series(prices)
    return np.log(p / p.shift(1))


def rolling_return(prices: pd.Series, window: int) -> pd.Series:
    if window <= 0:
        raise ValueError("window must be positive")
    p = _price_series(prices)
    return p / p.shift(window) - 1.0


def rolling_returns(prices: pd.Series, windows: tuple[int, ...] = DEFAULT_RETURN_WINDOWS) -> pd.DataFrame:
    if not windows:
        raise ValueError("windows must contain at least one value")
    return pd.DataFrame({f"return_{window}": rolling_return(prices, window) for window in windows})


def excess_returns(asset_returns: pd.Series, benchmark_returns: pd.Series) -> pd.Series:
    aligned = pd.concat([asset_returns, benchmark_returns], axis=1).dropna()
    if aligned.empty:
        raise ValueError("asset_returns and benchmark_returns must overlap")
    return aligned.iloc[:, 0] - aligned.iloc[:, 1]


def relative_strength(asset_prices: pd.Series, benchmark_prices: pd.Series, window: int = 20) -> pd.Series:
    if window <= 0:
        raise ValueError("window must be positive")
    asset = _price_series(asset_prices)
    benchmark = _price_series(benchmark_prices)
    aligned = pd.concat([asset, benchmark], axis=1).dropna()
    if aligned.empty:
        raise ValueError("asset_prices and benchmark_prices must overlap")
    asset_return = rolling_return(aligned.iloc[:, 0], window)
    benchmark_return = rolling_return(aligned.iloc[:, 1], window)
    return asset_return - benchmark_return
