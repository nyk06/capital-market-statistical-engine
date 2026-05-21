# Future Data Provider Integration Plan

This project is prepared for external market-data integrations, but it does not
implement any live provider calls yet.

## Provider Interface

Future providers must implement `MarketDataProvider` in `app.data.providers`:

- `get_prices(ticker, start, end, as_of=None)`
- `get_fundamentals(ticker, as_of=...)`
- `get_events(ticker, start, end, as_of=None)`
- `get_ownership(ticker, as_of=...)`

## Point-In-Time Requirements

Provider data must expose enough metadata to prevent lookahead bias:

- `as_of` or source timestamp for returned records
- explicit revision/restatement handling
- no use of data released after the requested analysis date

## Corporate Actions

Price data must identify adjustment status:

- `is_corporate_action_adjusted`
- adjustment basis or provider documentation
- no mixing raw and adjusted rows in one response

## Current Boundary

Only interfaces, records, and readiness reports exist. There are no network
calls, provider credentials, broker calls, or live market-data execution paths.
