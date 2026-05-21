# AGENTS.md — Capital Market Statistical Engine v2

## Mission
Build a research-only statistical-financial decision-support engine for equities and portfolios.

The system must help users test investment hypotheses, analyze stocks, evaluate signals, quantify risk, validate backtests, and produce conditional action frameworks. It must never execute trades or present guaranteed returns.

## Engineering Standards
- Python 3.11+.
- Use FastAPI for the API layer.
- Use Pydantic models for all external contracts.
- Keep modules small and testable.
- Every calculation function must be deterministic and side-effect free unless explicitly an ingestion/persistence function.
- No hidden network calls in core analytics modules.
- Avoid global mutable state.
- Use type hints throughout public functions.
- Add tests for every non-trivial function.
- Do not silently swallow exceptions that affect financial interpretation.
- Never hard-code live market credentials.

## Statistical Standards
Every analysis must follow:
1. Classify variables.
2. Define the research question.
3. Choose the valid method family.
4. Run descriptive statistics.
5. Check assumptions.
6. Estimate effect size and uncertainty.
7. Validate robustness.
8. Evaluate tradability after costs, slippage, liquidity, and risk.

Mandatory output concepts:
- sample size
- missing values
- effect size
- confidence interval or uncertainty interval
- practical/economic meaning
- data gaps
- bias risks

## Finance Standards
- No unconditional buy/sell commands.
- All decisions must be conditional: Reject, Watch, Setup Forming, Buy Setup, Hold, Reduce, Exit Candidate, Data Gap.
- Always consider benchmark, sector, liquidity, volatility, drawdown, dilution/event risk, and portfolio concentration.
- For small-cap biotech and event-driven names, prioritize event risk, liquidity, dilution, gap risk, and catalyst timing.

## Bias-Control Standards
Check for:
- lookahead bias
- survivorship bias
- selection bias
- data snooping
- multiple testing
- stale data
- corporate actions adjustment
- slippage and transaction costs
- regime dependency
- overfitting

## Security and Safety
- Do not implement live order execution.
- Do not add broker trading endpoints.
- Do not store API keys in code.
- Do not log secrets.
- Any future broker integration must be read-only or paper-trading unless the user explicitly creates a separate audited execution project.

## Testing Requirements
Before marking any task complete:
- Run `pytest -q`.
- Add or update tests.
- State any failing tests explicitly.
- If a package is missing, document it and avoid pretending the code was tested.

## Response Format for Codex Task Completion
Return:
- Summary
- Files changed
- Tests run
- Statistical/financial safeguards added
- Known limitations
- Next recommended task
