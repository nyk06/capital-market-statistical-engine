from dataclasses import dataclass

import pandas as pd

from app.risk.metrics import annualized_sharpe, max_drawdown


@dataclass(frozen=True)
class BacktestReport:
    total_return: float
    benchmark_return: float | None
    sharpe: float
    max_drawdown: float
    trades: int
    warnings: list[str]


def simple_signal_backtest(
    prices: pd.Series,
    signal: pd.Series,
    benchmark_prices: pd.Series | None = None,
    cost_per_trade: float = 0.001,
) -> BacktestReport:
    # Position is applied with one-period lag to avoid same-bar lookahead.
    p = pd.Series(prices, dtype="float64")
    sig = pd.Series(signal).reindex(p.index).fillna(0).astype(float)
    returns = p.pct_change().fillna(0)
    position = sig.shift(1).fillna(0).clip(0, 1)
    trades = int(position.diff().abs().fillna(0).sum())
    strategy_returns = position * returns - position.diff().abs().fillna(0) * cost_per_trade
    equity = (1 + strategy_returns).cumprod()
    total = float(equity.iloc[-1] - 1.0)
    bench_total = None
    if benchmark_prices is not None:
        b = pd.Series(benchmark_prices, dtype="float64")
        bench_total = float(b.iloc[-1] / b.iloc[0] - 1.0)
    return BacktestReport(
        total_return=total,
        benchmark_return=bench_total,
        sharpe=annualized_sharpe(strategy_returns),
        max_drawdown=max_drawdown(equity),
        trades=trades,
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
