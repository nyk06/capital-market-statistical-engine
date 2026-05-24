# Deployment and Security Readiness

This API is a research-only FastAPI service. It must not expose broker execution,
real-money order routing, or imperative trading advice.

## Required Environment

- `APP_ENV`: one of `development`, `test`, `staging`, `production`
- `ALLOW_LIVE_TRADING`: must remain `false`
- `CORS_ALLOWED_ORIGINS`: comma-separated allowed browser origins; empty means no browser origins
- `API_KEY_AUTH_ENABLED`: set to `true` for public GPT Actions deployments
- `GPT_ACTIONS_API_KEY`: set only when API key auth is enabled in a deployed environment

## Health Checks

- `/health`: backward-compatible lightweight health endpoint
- `/v1/health`: versioned health endpoint
- `/v1/ready`: readiness endpoint that verifies research-only safety config

## Docker

Build and run locally:

```bash
docker build -t capital-market-statistical-engine .
docker run --rm -p 8000:8000 capital-market-statistical-engine
```

The image includes a Docker healthcheck against `/v1/ready` and sets
`ALLOW_LIVE_TRADING=false` by default.

## Render

Use the Docker deployment path or the included `render.yaml` blueprint. Set the
service port to `8000`, configure only explicit environment variables, and keep
`CORS_ALLOWED_ORIGINS` empty unless a specific browser client is approved.

For public GPT Actions usage set:

```env
APP_ENV=production
ALLOW_LIVE_TRADING=false
API_KEY_AUTH_ENABLED=true
GPT_ACTIONS_API_KEY=<strong-secret>
CORS_ALLOWED_ORIGINS=
LOG_LEVEL=INFO
```

## Railway

Deploy from the Dockerfile. Set `APP_ENV=production`, keep
`ALLOW_LIVE_TRADING=false`, and validate `/v1/ready` after deployment.

## Fly.io

Deploy the Dockerfile with internal port `8000`. Add secrets through Fly secrets,
never through committed files.

## Cloud Run

Deploy the container with unauthenticated access disabled unless intentionally
publishing the API. If public access is enabled later, use one stable base URL and
one auth mechanism for GPT Actions.

## Pre-Deployment Gate

Run:

```bash
ruff check app tests
pytest -q
```

Then start locally and verify:

```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000
curl http://127.0.0.1:8000/v1/ready
curl http://127.0.0.1:8000/docs
```

## GPT Actions Authentication

Protected `/v1` analysis endpoints require `X-API-Key` when
`API_KEY_AUTH_ENABLED=true`. Health and readiness endpoints stay unauthenticated
so hosting platforms can monitor the service.
