# Troubleshooting

## Final Smoke Test Fails

Run:

```bash
python scripts/final_smoke_test.py
```

Common causes:

- `eval_reports/latest.json` is missing; run `python -m app.evals.runner`.
- The latest eval report does not show 50 passing scenarios.
- `.env.example` no longer keeps mock connector and disabled real-action defaults.
- A required handoff file such as `docs/RELEASE_NOTES_v0.1.0.md` is missing.
- Portfolio docs were edited and no longer contain required release markers.

## `make` Is Not Recognized

This Windows environment may not have `make` installed.

Use direct commands:

```bash
python scripts/check_project_memory.py
python -m pytest apps/api/app/tests
python -m ruff check apps/api/app scripts
python -m app.evals.runner
python -m uvicorn app.main:app --app-dir apps/api --reload --host 0.0.0.0 --port 8000
npm run dev --prefix apps/web -- --hostname 0.0.0.0 --port 3000
```

## Frontend Cannot Reach Backend

Check:

```bash
curl http://127.0.0.1:8000/api/health
curl http://127.0.0.1:8000/api/health/deep
```

Confirm:

```text
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

The frontend accepts either `http://localhost:8000` or `http://localhost:8000/api`.

## Deep Health Is Degraded

Inspect the failed check in:

```bash
python scripts/healthcheck.py
```

Common causes:

- Database file or volume is not writable.
- `EVAL_REPORT_DIR` cannot be created.
- `AGENT_PROVIDER` is not `mock`.
- `ENABLE_REAL_EXTERNAL_ACTIONS` was set to `true`.

## Connector Health Is Degraded

Check:

```bash
curl http://127.0.0.1:8000/api/connectors/health
```

Common causes:

- `CONNECTOR_MODE=real_readonly` without the matching read-only flag.
- `ENABLE_REAL_CONNECTORS=true` without a local token.
- A local token is missing or invalid.

Safe default:

```text
CONNECTOR_MODE=mock
ENABLE_REAL_CONNECTORS=false
ENABLE_REAL_WRITE_ACTIONS=false
ENABLE_REAL_DESTRUCTIVE_ACTIONS=false
```

## Eval Runner Fails

Run:

```bash
python -m pytest apps/api/app/tests/test_eval_scenario_loader.py
python -m pytest apps/api/app/tests/test_prompt_injection.py apps/api/app/tests/test_secret_masking.py
python -m app.evals.runner
```

If a scenario fails, open its replay URL and inspect the durable audit timeline before changing policy behavior.

Security hardening failures usually mean one of these boundaries changed:

- ToolFirewall did not see a proposed tool.
- PolicyEngine did not block or require approval.
- Prompt injection events were not written.
- Replay or Eval Markdown leaked an unmasked secret.
- Connector tools did not emit `connector.called` through the governed path.

## Docker Compose Fails

Validate configuration:

```bash
docker compose config
```

Reset volumes:

```bash
docker compose down -v
docker compose up --build
```

If Docker itself is unavailable, use the direct local commands in `docs/DEPLOYMENT.md`.

## Demo Data Looks Stale

Reset and seed:

```bash
python -m app.demo.reset
python -m app.demo.seed
```

The reset only removes demo-scoped task data and related demo events.
