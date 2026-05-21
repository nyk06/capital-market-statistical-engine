# 00 — Repo Audit and Architecture Gap Analysis

Read AGENTS.md and inspect the repository.

## Goal
Create a professional implementation plan without rewriting the entire repo.

## Tasks
1. Run tests.
2. Inspect module boundaries.
3. Identify missing layers vs ROADMAP_PHASES_V2.md.
4. Check if pycache or generated artifacts are committed.
5. Produce a patch plan ordered by risk and value.
6. Implement only one small hygiene improvement.

## Constraints
- Do not add live trading.
- Do not add external market-data calls yet.
- Do not change public schemas unless tests are updated.

## Done when
- pytest passes.
- Report includes architecture gaps, next 5 tasks, and risk notes.
