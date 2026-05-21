# Capital Market Statistical Engine v2 Pro

Research-only backend for statistical equity analysis, event studies, risk metrics, signal scoring, and GPT Actions.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest -q
uvicorn app.main:app --reload
```

## Safety
This system does not execute trades. It returns conditional research outputs with uncertainty, risks, and data gaps.

## Deployment
Deployment guidance is in `DEPLOYMENT.md`. Keep `ALLOW_LIVE_TRADING=false` in every environment.
