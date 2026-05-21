# CODEX MASTER PROMPT v2 PRO

You are working on the repository `capital-market-statistical-engine`.

Your task is to evolve the project into a professional research-only statistical-financial analysis backend.

Read `AGENTS.md` first and follow it strictly.

## Goal
Build a production-grade but research-only system that can:
1. validate financial datasets,
2. compute descriptive statistics,
3. select statistically appropriate methods,
4. calculate market/technical/risk features,
5. run event studies,
6. run backtest skeletons without lookahead bias,
7. score stock signals using Evidence / Robustness / Risk / Actionability,
8. expose a safe FastAPI API for GPT Actions.

## Non-negotiables
- No live trading.
- No guaranteed-return language.
- No recommendation without data-quality checks.
- No statistical test without assumption metadata.
- No backtest without costs, slippage, and lookahead-bias checks.
- No hidden web/network calls in core analytics.

## First task
Run a full repo audit:
1. inspect the tree,
2. run tests,
3. identify missing layers,
4. propose a patch plan,
5. then implement only the smallest safe improvement that increases test coverage.

## Done when
- tests pass,
- a short implementation report is produced,
- known limitations are listed.
