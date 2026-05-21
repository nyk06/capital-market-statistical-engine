import pandas as pd

from app.backtesting.engine import simple_signal_backtest, walk_forward_splits


def test_backtest_uses_lag_and_runs():
    prices = pd.Series([100, 101, 102, 103, 104])
    signal = pd.Series([0, 1, 1, 0, 0])
    report = simple_signal_backtest(prices, signal, cost_per_trade=0)
    assert report.trades >= 1
    assert report.warnings


def test_walk_forward_splits():
    splits = walk_forward_splits(100, 50, 10)
    assert splits
    train, test = splits[0]
    assert train.stop == test.start
