import pandas as pd
import pytest

from app.backtesting.engine import SignalContract, simple_signal_backtest, walk_forward_splits


def test_backtest_uses_lag_and_runs():
    prices = pd.Series([100, 101, 102, 103, 104])
    signal = pd.Series([0, 1, 1, 0, 0])
    report = simple_signal_backtest(prices, signal, cost_per_trade=0)
    assert report.trades >= 1
    assert report.warnings
    assert report.bias_checklist["next_bar_execution"] is True


def test_backtest_avoids_same_bar_lookahead():
    prices = pd.Series([100, 200])
    signal = pd.Series([0, 1])
    report = simple_signal_backtest(prices, signal, cost_per_trade=0, slippage_per_trade=0)
    assert report.total_return == 0.0


def test_backtest_costs_slippage_and_benchmark_relative_return():
    prices = pd.Series([100, 110, 121, 100])
    benchmark = pd.Series([100, 105, 110, 115])
    signal = pd.Series([0, 1, 1, 0])
    report = simple_signal_backtest(prices, signal, benchmark, cost_per_trade=0.001, slippage_per_trade=0.002)
    assert report.cost_paid > 0
    assert report.slippage_paid > 0
    assert report.benchmark_relative_return is not None
    assert report.bias_checklist["transaction_costs_included"] is True
    assert report.bias_checklist["slippage_included"] is True
    assert report.bias_checklist["benchmark_supplied"] is True


def test_signal_contract_rejects_lookahead_and_bounds():
    prices = pd.Series([100, 101, 102])
    with pytest.raises(ValueError, match="execution_lag"):
        simple_signal_backtest(prices, pd.Series([0, 1, 0]), signal_contract=SignalContract("bad", execution_lag=0))
    with pytest.raises(ValueError, match="SignalContract"):
        simple_signal_backtest(prices, pd.Series([0, 2, 0]))


def test_walk_forward_splits():
    splits = walk_forward_splits(100, 50, 10)
    assert splits
    train, test = splits[0]
    assert train.stop == test.start


def test_walk_forward_splits_validate_inputs():
    with pytest.raises(ValueError):
        walk_forward_splits(100, 0, 10)
    assert walk_forward_splits(10, 8, 5) == []
