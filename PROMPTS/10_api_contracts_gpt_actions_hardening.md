# 10 — API Contracts and GPT Actions Hardening

## Goal
Expose safe endpoints for GPT Actions.

## Tasks
- Version API under /v1.
- Add endpoints:
  - /v1/health
  - /v1/select_statistical_method
  - /v1/describe_dataset
  - /v1/analyze_ohlcv
  - /v1/event_study
  - /v1/analyze_portfolio
  - /v1/score_signal
- Ensure responses are JSON-safe and explicit about data gaps.
- Update OpenAPI schema.

## Done when
- TestClient tests cover each endpoint.
