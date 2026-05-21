# 01 — Data Contracts and Quality Gates

## Goal
Implement robust dataset contracts for OHLCV, portfolio positions, events, and signals.

## Tasks
- Add/extend Pydantic schemas for OHLCV rows, portfolio positions, event records, and signal records.
- Implement data quality scoring:
  - missingness
  - duplicate dates
  - invalid prices
  - non-positive volume
  - non-monotonic timestamps
  - corporate-action adjustment flag
- Add tests for invalid data.

## Done when
- invalid OHLCV rows are rejected or flagged.
- data-quality output includes grade and issue list.
- tests pass.
