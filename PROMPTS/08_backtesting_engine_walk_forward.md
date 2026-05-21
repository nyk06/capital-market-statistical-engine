# 08 — Backtesting Engine and Walk-Forward Skeleton

## Goal
Build a bias-aware backtesting skeleton.

## Tasks
- signal contract
- vectorized backtest with next-bar execution assumption
- transaction costs and slippage
- benchmark-relative return
- performance metrics
- walk-forward split generator
- bias checklist in report

## Constraints
- Do not implement live execution.
- Do not optimize parameters by default.

## Done when
- tests verify that signals use next-period returns and avoid lookahead.
