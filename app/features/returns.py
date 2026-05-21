import numpy as np
import pandas as pd


def simple_returns(prices: pd.Series) -> pd.Series:
    return pd.Series(prices, dtype="float64").pct_change()


def log_returns(prices: pd.Series) -> pd.Series:
    p = pd.Series(prices, dtype="float64")
    return np.log(p / p.shift(1))


def rolling_return(prices: pd.Series, window: int) -> pd.Series:
    p = pd.Series(prices, dtype="float64")
    return p / p.shift(window) - 1.0


def excess_returns(asset_returns: pd.Series, benchmark_returns: pd.Series) -> pd.Series:
    aligned = pd.concat([asset_returns, benchmark_returns], axis=1).dropna()
    if aligned.empty:
        return pd.Series(dtype="float64")
    return aligned.iloc[:, 0] - aligned.iloc[:, 1]
