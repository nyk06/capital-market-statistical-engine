from dataclasses import dataclass

import pandas as pd

from app.risk.metrics import annualized_sharpe, max_drawdown


@dataclass(frozen=True)
class SignalContract:
    name: str
    execution_lag: int = 1
    min_value: float = 0.0
    max_value: float = 1.0


@dataclass(frozen=True)
class BacktestReport:
    total_return: float
    benchmark_return: float | None
    benchmark_relative_return: float | None
    sharpe: float
    max_drawdown: float
    trades: int
    turnover: float
    cost_paid: float
    slippage_paid: float
    bias_checklist: dict[str, bool]
    warnings: list[str]


def simple_signal_backtest(
    prices: pd.Series,
    signal: pd.Series,
    benchmark_prices: pd.Series | None = None,
    cost_per_trade: float = 0.001,
    slippage_per_trade: float = 0.0,
    signal_contract: SignalContract | None = None,
) -> BacktestReport:
    contract = signal_contract or SignalContract(name="binary_long")
    if contract.execution_lag < 1:
        raise ValueError("execution_lag must be at least 1 to avoid lookahead bias")
    if cost_per_trade < 0 or slippage_per_trade < 0:
        raise ValueError("cost_per_trade and slippage_per_trade cannot be negative")
    p = pd.Series(prices, dtype="float64")
    if p.empty:
        raise ValueError("prices must contain at least one observation")
    sig = pd.Series(signal).reindex(p.index).fillna(0).astype(float)
    if ((sig < contract.min_value) | (sig > contract.max_value)).any():
        raise ValueError("signal values violate SignalContract bounds")
    returns = p.pct_change().fillna(0)
    position = sig.shift(contract.execution_lag).fillna(0).clip(contract.min_value, contract.max_value)
    trade_sizes = position.diff().abs().fillna(position.abs())
    trades = int((trade_sizes > 0).sum())
    turnover = float(trade_sizes.sum())
    total_cost_rate = cost_per_trade + slippage_per_trade
    strategy_returns = position * returns - trade_sizes * total_cost_rate
    equity = (1 + strategy_returns).cumprod()
    total = float(equity.iloc[-1] - 1.0)
    bench_total = None
    relative = None
    if benchmark_prices is not None:
        b = pd.Series(benchmark_prices, dtype="float64")
        if b.empty:
            raise ValueError("benchmark_prices must contain at least one observation")
        bench_total = float(b.iloc[-1] / b.iloc[0] - 1.0)
        relative = float(total - bench_total)
    checklist = {
        "next_bar_execution": contract.execution_lag >= 1,
        "transaction_costs_included": cost_per_trade > 0,
        "slippage_included": slippage_per_trade > 0,
        "benchmark_supplied": benchmark_prices is not None,
        "no_parameter_optimization": True,
        "research_only": True,
    }
    return BacktestReport(
        total_return=total,
        benchmark_return=bench_total,
        benchmark_relative_return=relative,
        sharpe=annualized_sharpe(strategy_returns),
        max_drawdown=max_drawdown(equity),
        trades=trades,
        turnover=turnover,
        cost_paid=float((trade_sizes * cost_per_trade).sum()),
        slippage_paid=float((trade_sizes * slippage_per_trade).sum()),
        bias_checklist=checklist,
        warnings=["research-only backtest", "uses one-period lag to reduce lookahead bias"],
    )


def walk_forward_splits(n: int, train_size: int, test_size: int, step: int | None = None) -> list[tuple[slice, slice]]:
    if train_size <= 0 or test_size <= 0:
        raise ValueError("train_size and test_size must be positive")
    step = step or test_size
    out = []
    start = 0
    while start + train_size + test_size <= n:
        out.append((slice(start, start + train_size), slice(start + train_size, start + train_size + test_size)))
        start += step
    return out
