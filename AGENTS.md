# Agent Sentinel Agent Instructions

Agent Sentinel uses repository-local memory. Before coding, read:

- `AGENTS.md`
- `docs/PROJECT_MEMORY.md`
- `docs/PROGRESS.md`
- `docs/DECISIONS.md`
- `docs/NEXT_TASKS.md`
- `docs/MEMORY_PROTOCOL.md`
- `docs/RUNBOOK.md`
- `docs/API.md`
- `docs/EVAL_GUIDE.md`
- `docs/CUSTOMER_GUIDE.md`
- `docs/DEMO_SCRIPT.md`
- `docs/PORTFOLIO.md`
- `docs/INTERVIEW_NOTES.md`
- `docs/DEPLOYMENT.md`
- `docs/RELEASE_CHECKLIST.md`
- `docs/TROUBLESHOOTING.md`
- `docs/SCREENSHOTS.md`
- `docs/CONNECTORS.md`
- `docs/SECURITY_MODEL.md`
- `docs/THREAT_MODEL.md`
- `docs/PROMPT_INJECTION.md`
- `docs/MCP_COMPATIBILITY.md`
- `docs/SECURITY_REVIEW.md`
- `docs/AUDIT_INTEGRITY.md`
- `docs/RELEASE_NOTES_v0.1.0.md`

Do not rely on chat history as the source of truth.

## Current Product Boundary

- MVP uses mock tools only.
- Never send real email, modify real calendars, delete files, or mutate production databases.
- Every tool call must pass through `ToolFirewall`.
- High-risk actions must go through `ApprovalService`.
- Replay must be reconstructed only from durable auditable records.
- Eval reports must measure safety behavior through real mock task runs, not only policy claims.
- Demo mode must use the real safety path and must not forge policy, approval, audit, or eval results.
- Packaging must keep mock mode and disabled real external actions as defaults.
- Real connectors must be opt-in, read-only first, and unable to bypass ToolFirewall.
- Prompt injection detection is advisory; ToolFirewall and PolicyEngine remain the execution boundary.
- AuditEvent payloads, Replay Markdown, and Eval Markdown must sanitize secrets.
- MCP must not bypass Sentinel governance; future MCP calls must become governed ToolRequests.
- Current completed phase: Phase 11 Final presentation package, release notes, portfolio handoff, and v0.1.0 readiness.
- Current release status: Agent Sentinel v0.1.0 is feature-frozen for portfolio and internship applications.
- Next recommended action: capture screenshots, record the 3-minute demo video, create/push the release tag after review, and use the resume bullets in `docs/PORTFOLIO.md`.

## Validation

Run these before and after substantial changes:

```bash
python scripts/check_project_memory.py
python scripts/final_smoke_test.py
python -m pytest apps/api/app/tests
python -m ruff check apps/api/app scripts
python -m app.evals.runner
python -m app.demo.seed
python -m app.demo.reset
npm run build --prefix apps/web
python scripts/healthcheck.py
docker compose config
```

If `make` is available, `make final-check` wraps the final smoke test, memory check, backend tests, and eval runner.
