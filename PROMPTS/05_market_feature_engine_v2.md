# 05 — Market Feature Engine v2

## Goal
Compute core features from OHLCV data without network calls.

## Tasks
- returns, log returns, excess returns
- rolling returns 5/20/60/120/252
- SMA/EMA and distance to averages
- rolling volatility
- ATR
- volume z-score
- relative strength vs benchmark series
- liquidity score from dollar volume

## Done when
- all features are deterministic and tested.
- missing inputs produce explicit errors or DATA_GAP output.
