# 09 — Decision Engine and No-Go Rules

## Goal
Make decisions conditional and auditable.

## Tasks
- Implement Evidence / Robustness / Risk / Actionability score aggregation.
- Add no-go rule evaluator:
  - insufficient data
  - low liquidity
  - excessive drawdown
  - missing benchmark
  - event/dilution risk unknown
  - failed robustness
- Implement state machine: Reject, Watch, Setup Forming, Buy Setup, Hold, Reduce, Exit Candidate, Data Gap.

## Done when
- high evidence + high risk + low actionability does NOT become Buy Setup.
- tests cover no-go overrides.
