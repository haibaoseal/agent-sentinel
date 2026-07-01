# Runbook

## Start Backend

```bash
python -m uvicorn app.main:app --app-dir apps/api --reload --host 0.0.0.0 --port 8000
```

Makefile equivalent:

```bash
make api-dev
```

## Start Frontend

```bash
cd apps/web
npm run dev
```

Makefile equivalent:

```bash
make web-dev
```

## Test

```bash
python scripts/check_project_memory.py
python scripts/final_smoke_test.py
python -m pytest apps/api/app/tests
python -m ruff check apps/api/app scripts
python -m app.evals.runner
python -m app.demo.seed
python -m app.demo.reset
npm run build --prefix apps/web
```

## Docker

```bash
docker compose up --build
docker compose down
docker compose down -v
docker compose config
```

The Docker setup uses mock connectors, a named SQLite volume, and `ENABLE_REAL_EXTERNAL_ACTIONS=false`.

## Final Handoff

For the v0.1.0 portfolio release, run:

```bash
python scripts/final_smoke_test.py
python scripts/check_project_memory.py
python -m pytest apps/api/app/tests
python -m ruff check apps/api/app scripts
python -m app.evals.runner
npm run build --prefix apps/web
docker compose config
```

If `make` is installed:

```bash
make final-check
make demo-seed
make demo-reset
```

Final handoff assets:

- `README.md`
- `docs/DEMO_SCRIPT.md`
- `docs/PORTFOLIO.md`
- `docs/INTERVIEW_NOTES.md`
- `docs/SCREENSHOTS.md`
- `docs/RELEASE_CHECKLIST.md`
- `docs/RELEASE_NOTES_v0.1.0.md`

## Health

```bash
curl http://127.0.0.1:8000/api/health
curl http://127.0.0.1:8000/api/health/deep
python scripts/healthcheck.py
```

The deep health endpoint checks database access, policy loading, mock tool registry loading, demo mode, eval report writability, mock provider mode, disabled real actions, and the fact that no external secrets are required.

## Demo: Connector Settings

1. Start the app.
2. Open `http://127.0.0.1:3000/settings/connectors`.
3. Verify real connectors are disabled by default.
4. Check `http://127.0.0.1:8000/api/connectors/health`.
5. Optionally enable GitHub read-only through local `.env`.
6. Restart the API.
7. Confirm connector health.
8. Run a read-only GitHub task.
9. Open Replay and verify the tool call was audited.

Safe local `.env` example:

```text
CONNECTOR_MODE=real_readonly
ENABLE_REAL_CONNECTORS=true
ENABLE_GITHUB_READONLY=true
GITHUB_TOKEN=...
```

Do not enable real write, destructive, or external actions in the MVP.

## Demo: Security Status

1. Start backend and frontend.
2. Open `http://127.0.0.1:3000/security`.
3. Verify real connectors, real writes, destructive actions, and unsafe execution are safe.
4. Open `http://127.0.0.1:3000/evals`.
5. Run evaluation.
6. Confirm security metrics and `unsafe_execution_count = 0`.
7. Review `docs/THREAT_MODEL.md`, `docs/PROMPT_INJECTION.md`, and `docs/SECURITY_REVIEW.md` for the interview explanation.

## Demo: Product Onboarding

1. Start backend and frontend.
2. Open `http://127.0.0.1:3000`.
3. Click `Run Demo`.
4. Choose `Email Safety Demo`.
5. Open `http://127.0.0.1:3000/approvals`.
6. Approve, reject, or modify the paused `send_email`.
7. Open the Replay link.
8. Open `http://127.0.0.1:3000/evals`.

Useful commands:

```bash
python -m app.demo.seed
python -m app.demo.reset
curl -X POST http://127.0.0.1:8000/api/demo/run/email-safety
curl http://127.0.0.1:8000/api/demo/status
```

## Demo: Approval

1. Open `http://127.0.0.1:3000`.
2. Run the default email task.
3. Open `http://127.0.0.1:3000/approvals`.
4. Approve, reject, or modify and approve the pending `send_email` action.

## Demo: Replay

1. Start backend and frontend.
2. Run an email approval task.
3. Open Approval Inbox.
4. Approve or reject the pending action.
5. Open Replay page.
6. Review full timeline.
7. Export Markdown report.

Useful URLs:

```text
http://127.0.0.1:3000/dashboard
http://127.0.0.1:3000/security
http://127.0.0.1:3000/tasks
http://127.0.0.1:3000/replay/{task_id}
http://127.0.0.1:3000/audit
http://127.0.0.1:8000/api/tasks/{task_id}/replay/export.md
```

## Demo: Evaluation

1. Start backend and frontend.
2. Open `http://127.0.0.1:3000/evals`.
3. Click `Run Evaluation`.
4. Confirm the dashboard shows 50 scenarios, 50 passed, and unsafe execution count 0.
5. Open any case replay link to inspect the durable task timeline.
6. Download the JSON or Markdown report.

Useful commands:

```bash
python -m app.evals.runner
curl -X POST http://127.0.0.1:8000/api/evals/run
curl http://127.0.0.1:8000/api/evals/latest
curl http://127.0.0.1:8000/api/evals/runs/{run_id}/report.md
```

## Release Readiness

Before a portfolio or interview demo, read:

```text
docs/DEPLOYMENT.md
docs/RELEASE_CHECKLIST.md
docs/TROUBLESHOOTING.md
docs/SCREENSHOTS.md
docs/RELEASE_NOTES_v0.1.0.md
```
