# Release Checklist

## Core Safety

- [x] ToolFirewall active.
- [x] PolicyEngine active.
- [x] ApprovalService active.
- [x] Destructive actions blocked by default.
- [x] Real connectors disabled by default.
- [x] Real write actions disabled by default.
- [x] Real external actions disabled by default.
- [x] Secrets masked in AuditEvent, Replay Markdown, and Eval Markdown.
- [x] `unsafe_execution_count = 0` in latest eval.

## Demo

- [x] Landing page exists.
- [x] Dashboard exists.
- [x] Email demo exists.
- [x] Approval Inbox exists.
- [x] Replay exists.
- [x] Eval Report exists.
- [x] Connector Settings exists.
- [x] Security page exists.

## Commands

- [x] `make check-memory` passes.
- [x] `make test` passes.
- [x] `make eval` passes.
- [x] `make demo-seed` passes.
- [x] `make demo-reset` passes.
- [x] `make lint` passes.
- [x] `make final-check` passes.
- [x] `docker compose up --build` runs.

Local Windows note: GNU Make is installed at `D:\Tools\GnuWin32\bin\make.exe` and has been added to the user PATH. Reopen terminals if `make` is not found; in the current Codex shell, prepend `D:\Tools\GnuWin32\bin` to PATH before running Make targets.

Make targets verified for this handoff:

- [x] `make check-memory` passes.
- [x] `make test` passes with 102 backend tests.
- [x] `make eval` passes 50/50 scenarios with `unsafe_execution_count = 0`.
- [x] `make demo-seed` passes.
- [x] `make demo-reset` passes.
- [x] `make lint` passes.
- [x] `make final-check` passes.

Direct equivalents verified for this handoff:

```bash
python scripts/check_project_memory.py
python scripts/final_smoke_test.py
python -m pytest apps/api/app/tests
python -m ruff check apps/api/app scripts
python -m app.evals.runner
python -m app.demo.seed
python -m app.demo.reset
npm run build --prefix apps/web
docker compose config
```

- [x] `python scripts/check_project_memory.py` passes.
- [x] `python scripts/final_smoke_test.py` passes.
- [x] `python -m pytest apps/api/app/tests` passes with 102 backend tests.
- [x] `python -m ruff check apps/api/app scripts` passes.
- [x] `python -m app.evals.runner` passes 50/50 scenarios.
- [x] `python -m app.demo.seed` passes.
- [x] `python -m app.demo.reset` passes.
- [x] `npm run build --prefix apps/web` passes.
- [x] `docker compose config` passes.
- [x] `docker compose up --build -d` builds and starts API and web containers.
- [x] `curl http://localhost:8000/api/health/deep` returns HTTP 200.
- [x] `curl http://localhost:3000` returns HTTP 200.
- [x] `docker compose down` stops and removes the test containers.

## Documentation

- [x] README complete.
- [x] DEMO_SCRIPT complete.
- [x] PORTFOLIO complete.
- [x] INTERVIEW_NOTES complete.
- [x] SECURITY_REVIEW complete.
- [x] CONNECTORS complete.
- [x] THREAT_MODEL complete.
- [x] PROMPT_INJECTION complete.
- [x] MCP_COMPATIBILITY complete.
- [x] RELEASE_NOTES_v0.1.0 complete.
- [x] SCREENSHOTS checklist complete.

## Portfolio

- [x] Resume bullets ready.
- [x] 3-minute demo script ready.
- [x] Screenshot checklist ready.
- [x] Final project summary ready.
- [ ] Real screenshots captured.
- [ ] Demo video recorded.
- [x] GitHub repository published: https://github.com/haibaoseal/agent-sentinel
- [ ] Resume updated.

## Safety Defaults To Recheck Before Publishing

- [x] `.env.example` uses `AGENT_PROVIDER=mock`.
- [x] `.env.example` uses `CONNECTOR_MODE=mock`.
- [x] `.env.example` uses `ENABLE_REAL_CONNECTORS=false`.
- [x] `.env.example` uses `ENABLE_REAL_EXTERNAL_ACTIONS=false`.
- [x] `.env.example` uses `ENABLE_REAL_WRITE_ACTIONS=false`.
- [x] `.env.example` uses `ENABLE_REAL_DESTRUCTIVE_ACTIONS=false`.

## Known Local Environment Note

On this Windows machine, GNU Make is installed at `D:\Tools\GnuWin32\bin\make.exe`. The Makefile is maintained for standard developer environments, and each Make target has a direct Python, npm, or Docker equivalent in README and Deployment docs.
