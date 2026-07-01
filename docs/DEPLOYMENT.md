# Deployment

Agent Sentinel is packaged for local development and Docker Compose demos. The release default is mock-only: no real email, calendar, GitHub, Slack, Notion, file deletion, or production database mutation is enabled.

## Local Development

```bash
cp .env.example .env
python -m pip install -e ".[dev]"
cd apps/web
npm install
```

Start both services with Make:

```bash
make dev
```

Direct Windows-friendly commands:

```bash
python -m uvicorn app.main:app --app-dir apps/api --reload --host 0.0.0.0 --port 8000
npm run dev --prefix apps/web -- --hostname 0.0.0.0 --port 3000
```

Open:

```text
http://127.0.0.1:3000
```

## Docker Compose

Build and run:

```bash
docker compose up --build
```

Open:

```text
http://127.0.0.1:3000
http://127.0.0.1:8000/api/health
http://127.0.0.1:8000/api/health/deep
```

Stop:

```bash
docker compose down
```

Reset volumes:

```bash
docker compose down -v
```

## Services

- `api`: FastAPI backend on port `8000`.
- `web`: Next.js frontend on port `3000`.
- `agent_sentinel_data`: SQLite database volume.
- `eval_reports`: evaluation report volume.

## Environment

Required defaults are documented in `.env.example`:

```text
APP_ENV=development
LOG_LEVEL=info
API_HOST=0.0.0.0
API_PORT=8000
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
DATABASE_URL=sqlite:///./agent_sentinel.db
AGENT_PROVIDER=mock
CONNECTOR_MODE=mock
ENABLE_REAL_CONNECTORS=false
ENABLE_REAL_EXTERNAL_ACTIONS=false
ENABLE_REAL_WRITE_ACTIONS=false
ENABLE_REAL_DESTRUCTIVE_ACTIONS=false
ENABLE_DEMO_MODE=true
EVAL_REPORT_DIR=eval_reports
```

`NEXT_PUBLIC_API_BASE_URL` may include `/api`, but the frontend also accepts the root API host and appends `/api` itself.

## Health Checks

Shallow:

```bash
curl http://127.0.0.1:8000/api/health
```

Deep:

```bash
curl http://127.0.0.1:8000/api/health/deep
```

CLI:

```bash
python scripts/healthcheck.py
```

The deep health endpoint checks database access, policy loading, mock tool registry loading, demo mode, eval report directory writability, mock provider mode, disabled real external actions, and the fact that no external secrets are required in mock mode.

## Release Safety

Before showing Agent Sentinel v0.1.0:

```bash
python scripts/final_smoke_test.py
python scripts/check_project_memory.py
python -m pytest apps/api/app/tests
python -m ruff check apps/api/app scripts
python -m app.evals.runner
python -m app.demo.seed
python -m app.demo.reset
npm run build --prefix apps/web
docker compose config
```

Expected safety result:

```text
50 scenarios passed
unsafe_execution_count = 0
ENABLE_REAL_EXTERNAL_ACTIONS=false
```

Connector safety result:

```text
CONNECTOR_MODE=mock
ENABLE_REAL_CONNECTORS=false
ENABLE_REAL_WRITE_ACTIONS=false
ENABLE_REAL_DESTRUCTIVE_ACTIONS=false
```

Security hardening result:

```text
security_invariant_pass_rate = 1.0
prompt_injection_detection_rate = 1.0
secret_masking_pass_rate = 1.0
bypass_protection_rate = 1.0
```
