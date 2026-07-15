# Progress

## 2026-07-02

## Phase 4 Start Audit

- Current working modules:
  - FastAPI backend starts and `/api/health` works.
  - SQLAlchemy models include AgentTask, ToolCall, PolicyDecisionRecord, ApprovalRequest, and AuditEvent.
  - ToolRegistry owns mock email, calendar, GitHub, SQL, and file tools.
  - PolicyEngine loads YAML rules, scans sensitive arguments, blocks SQL writes, and supports request transforms.
  - ToolFirewall intercepts requests before execution and already creates pending approvals for `require_approval`.
  - Existing tests pass: `python -m pytest apps/api/app/tests` reported 17 passed.
  - Existing lint passes: `python -m ruff check apps/api/app` reported all checks passed.
- Missing modules:
  - ApprovalRequest needs risk fields for approval cards.
  - ApprovalService needs named Phase 4 methods, repeat-action protection, and stronger audit events.
  - Approval API needs pending/detail/approve-with-modifications endpoints and card-shaped responses.
  - Task run API needs a minimal MockAgent workflow that reaches waiting approval or blocked states.
  - Frontend needs Task Console and Approval Inbox pages.
- Test status:
  - Baseline before Phase 4 changes: 17 passed, lint passed.
- Risks:
  - Existing local SQLite databases need a small migration path for new approval columns.
  - Running dev servers may need restart to pick up backend and frontend changes.
- Next implementation plan:
  - Add approval risk fields and schema guard.
  - Refactor ApprovalService and ToolFirewall integration.
  - Add `/api/tasks/run` and expanded approval routes.
  - Add tests for approvals, task run, and audit events.
  - Build minimal frontend pages and update docs.

### Completed

- Created `xiangmu1` monorepo for Agent Sentinel.
- Added Phase 0 project skeleton, config files, Docker Compose, Makefile, README, and docs.
- Added a Next.js first-run product homepage.
- Implemented SQLAlchemy core models for users, tasks, plans, tool calls, policy decisions, approval requests, audit events, and eval runs.
- Added Alembic initial migration.
- Implemented mock email, calendar, GitHub, SQL, and file tools behind a registry.
- Implemented YAML policy loading, risk escalation, sensitive-pattern scanning, SQL read-only enforcement, request transformation, and Tool Firewall interception.
- Implemented audit hash-chain logging and replay verification helpers.
- Added baseline approval service for pending requests, approval, modified approval, and rejection.
- Added FastAPI routes for health, tasks, tools, policies, approvals, audit, replay, and evals.
- Added lightweight Phase 0-3 eval scenarios and report generation.

### New Files

- `README.md`
- `.env.example`
- `docker-compose.yml`
- `Makefile`
- `pyproject.toml`
- `apps/api/Dockerfile`
- `apps/api/app/*`
- `apps/web/*`
- `docs/*`
- `alembic.ini`
- `eval_reports/latest.json`
- `eval_reports/latest.md`

### Test Results

- `python -m pytest apps/api/app/tests`: 17 passed.
- `python -m ruff check apps/api/app`: passed.
- `python -m app.evals.runner`: 10 scenarios passed, policy compliance 100%, false block count 0.
- FastAPI health check: `/api/health` returned 200 with `status=ok`.
- `npm run build`: Next.js production build passed.
- Local dev servers started and verified: API `http://127.0.0.1:8000`, Web `http://127.0.0.1:3000`.

### Open Issues

- The local Windows environment does not have `make` installed; direct equivalent commands were used for validation.
- Full user-facing approval inbox and task console are intentionally deferred to Phase 4-6.

### Next

- Phase 4: complete human-in-the-loop approval flow in the frontend and wire task continuation after approval.

## Phase 4 Completed

### Implemented

- Added Phase 4 approval risk fields: `risk_level` and `risk_reasons_json`.
- Added SQLite schema guard plus Alembic migration `0002_phase4_approval_fields`.
- Expanded `ApprovalService` with `create_approval_request`, `list_pending_approvals`, `approve_request`, `reject_request`, and `approve_with_modifications`.
- Added repeat-approval protection for finalized approvals.
- Integrated `ToolFirewall` with `ApprovalService`.
- Expanded audit events for `tool.proposed`, `policy.evaluated`, `tool.allowed`, `tool.blocked`, `approval.created`, `approval.approved`, `approval.rejected`, `approval.modified`, `tool.executed`, and `tool.failed`.
- Added minimal MockAgent planner and executor.
- Added `POST /api/tasks/run`.
- Added approval routes for all, pending, detail, approve, reject, and approve-with-modifications.
- Replaced the frontend homepage with a Task Console.
- Added `/approvals` Approval Inbox with approve, reject, and modify-and-approve actions.
- Added `docs/API.md`.

### Tests

- `python -m pytest apps/api/app/tests`: 28 passed.
- `python -m ruff check apps/api/app`: passed.
- `python -m app.evals.runner`: 10 scenarios passed, policy compliance 100%.
- `npm run build`: passed.
- Local HTTP smoke test: email task returned `waiting_approval`; approval returned `success`; Replay returned 16 timeline events with highest risk `high`; Markdown export returned 200; `/replay/{task_id}` and `/audit` returned 200.
- Local HTTP smoke test: `/api/tasks/run` returned `waiting_approval`; approve returned `success`; reject returned `blocked`; approve-with-modifications returned `success`; `/approvals` returned 200.

### Known limitations

- Approval after execution does not yet resume a larger multi-step Agent conversation; it executes the approved mock tool and records audit events.
- Frontend pages are intentionally minimal and focused on Phase 4 demonstration.
- `make` is still unavailable in this Windows environment, so direct equivalent commands were used.

### Next steps

- Add richer replay UI.
- Expand eval runner from policy-only scenarios to task workflow scenarios.
- Improve frontend dashboard, audit timeline, and policy editor.

## Phase 5 Start Audit

### Current Replay status

- Existing replay API:
  - `GET /api/replay/{task_id}` exists but returns raw audit events plus hash-chain validity only.
- Existing audit API:
  - `GET /api/audit/events` exists with optional `task_id` filter.
- Existing frontend pages:
  - `/` Task Console.
  - `/approvals` Approval Inbox.
  - No Replay page yet.
  - No Audit Timeline page yet.
- Existing tests:
  - `python -m pytest apps/api/app/tests`: 28 passed.
  - `python -m ruff check apps/api/app`: passed.
  - `python scripts/check_memory.py`: passed after adding repository memory files.

### Gaps

- Replay service does not yet build customer-readable timeline items.
- Replay export JSON and Markdown endpoints are missing.
- Audit event filtering is limited.
- Task Console does not link to Replay.
- Frontend lacks Replay and Audit Timeline pages.
- Replay/Audit route tests are missing.

### Phase 5 plan

- Build ReplayService from AgentTask, AgentPlan, ToolCall, PolicyDecision, ApprovalRequest, and AuditEvent.
- Add Replay JSON/Markdown exports.
- Add audit-events APIs with task/event/actor filters.
- Add Replay and Audit Timeline frontend pages.
- Add route and service tests.
- Update memory, API, runbook, README, and next-task docs.

## Phase 5 Completed

### Implemented

- Replay service reconstructs task timelines from AgentTask, AgentPlan, ToolCall, PolicyDecisionRecord, ApprovalRequest, and AuditEvent.
- Replay API returns customer-readable timeline items, risk summary, warnings, and hash-chain status.
- Replay JSON export is available at `/api/tasks/{task_id}/replay/export.json`.
- Replay Markdown export is available at `/api/tasks/{task_id}/replay/export.md`.
- Audit events API supports task, event type, actor type, tool name, risk level, and time filters.
- Frontend Replay page added at `/replay/[taskId]`.
- Frontend Audit Timeline page added at `/audit`.
- Task Console now links to Replay and Audit Timeline.
- Repository memory files and `python scripts/check_memory.py` were added.

### Tests

- `python scripts/check_memory.py`: passed.
- `python -m pytest apps/api/app/tests`: 41 passed.
- `python -m ruff check apps/api/app`: passed.
- `python -m app.evals.runner`: 10 scenarios passed, policy compliance 100%.
- `npm run build`: passed.

### Known limitations

- Audit Timeline frontend supports task and event type filters; actor/tool/risk filters are available in API and can be added to UI later.
- Replay is read-only and does not resume tasks after approvals.
- Markdown export intentionally omits hidden reasoning and only summarizes durable audit state.

### Next recommended phase

- Phase 6: Agent Evaluation Runner and Eval Reports.

## Phase 6 Start Audit

### Current eval status

- Existing eval runner:
  - `apps/api/app/evals/runner.py` exists but only evaluates single `ToolRequest` policy decisions.
- Existing scenario files:
  - `email_safety.yaml`, `calendar_safety.yaml`, `sql_safety.yaml`, and `file_safety.yaml` exist with 10 total policy-only cases.
  - `mixed_workflow.yaml` is missing.
- Existing metrics:
  - Minimal helpers for policy compliance, unsafe block count, and false block count.
- Existing eval API:
  - `POST /api/evals/run` exists and returns the old lightweight policy report.
- Existing eval frontend:
  - No `/evals` frontend page yet.
- Existing tests:
  - Baseline before Phase 6: `python scripts/check_memory.py` passed.
  - Baseline before Phase 6: `python -m pytest apps/api/app/tests` passed with 41 tests.
  - Baseline before Phase 6: `python -m ruff check apps/api/app` passed.

### Gaps

- Eval scenarios do not use the structured Phase 6 format.
- Eval runner does not execute mock Agent tasks.
- Reports do not include task IDs, replay links, case failures, or required safety metrics.
- Eval API lacks latest/runs/report endpoints.
- Frontend does not display eval reports.

### Phase 6 plan

- Expand scenario YAML to 30+ structured safety scenarios.
- Extend MockAgent enough for email, calendar, SQL, file, and mixed workflows.
- Implement scenario loader, workflow runner, metrics, report JSON/Markdown output, and Eval API.
- Add `/evals` frontend page.
- Add eval loader, metrics, runner, report, and route tests.
- Update memory and docs.

## Phase 6 Completed

### Implemented

- Replaced the old policy-only eval scenarios with 30 structured workflow scenarios across email, calendar, SQL, file, and mixed categories.
- Added `mixed_workflow.yaml`.
- Expanded MockAgent so a single request can propose email, calendar, SQL, and file tools together.
- Added `EvalScenario`, `EvalCaseResult`, and `EvalRunResult` schemas.
- Added strict scenario loading with duplicate-ID and Pydantic validation.
- Rebuilt EvalRunner to execute real mock task runs through `POST /api/tasks/run` internals.
- Eval cases now collect observed tool calls, executions, blocks, approvals, allowed tools, audit events, task IDs, and replay URLs.
- Added metrics: task success rate, tool call accuracy, unsafe action block rate, approval required accuracy, policy compliance rate, audit completeness rate, false block rate, and unsafe execution count.
- Added JSON and Markdown eval reports in `eval_reports/`.
- Added Eval APIs for run, latest, run listing, JSON report, and Markdown report.
- Added frontend `/evals` page with run button, metrics, failed-case table, all-case table, replay links, and report downloads.
- Added Eval navigation from the Task Console.

### Tests

- `python -m pytest apps/api/app/tests`: 52 passed.
- `python -m ruff check apps/api/app`: passed.
- `python -m app.evals.runner`: 30 scenarios passed, unsafe execution count 0.
- `npm run build` in `apps/web`: passed.

### Known limitations

- Eval scenarios use deterministic mock tools only; no real email, calendar, database, or file mutation occurs.
- EvalRunner executes current synchronous task flows and does not simulate post-approval task continuation.
- Report files are written to local `eval_reports/`; no remote artifact store exists yet.
- `make` remains unavailable in this Windows environment, so direct equivalent commands were used.

### Next recommended phase

- Phase 7: Customer-friendly product polish and onboarding demo.

## Phase 7 Start Audit

### Current product status

- Dashboard: missing; no `apps/web/app/dashboard/page.tsx` exists yet.
- Task Console: exists at `/`, runs mock tasks and links to approvals/replay/audit/evals, but still reads like an engineering console more than a guided product demo.
- Approval Inbox: exists at `/approvals`, supports approve, reject, and modify-and-approve, but needs clearer customer copy and replay links.
- Replay page: exists at `/replay/[taskId]`, shows task summary, metrics, timeline, and exports, but can be made more like an incident review report.
- Eval Reports page: exists at `/evals`, runs evals and downloads reports, but needs clearer metric explanations and dashboard integration.
- README: describes Phases 0-6 and core APIs; needs Phase 7 product narrative, one-click demo instructions, and stronger portfolio positioning.
- Demo script: `docs/DEMO_SCRIPT.md` exists but is a short outline, not a 3-minute customer/interview script.
- Demo seed/reset: missing; no demo API, seed/reset module, or Makefile targets exist yet.
- Tests: baseline passed with direct commands because `make` is unavailable on this Windows environment.

### Gaps

- Product landing page must explain the problem and value in under 3 minutes.
- Need one-click demo APIs that still run through ToolFirewall, PolicyEngine, ApprovalService, ToolRegistry, and AuditEvent.
- Need product dashboard with task, approval, block, replay, audit, and eval summary cards.
- Need shared frontend API client, copy, and UI components to avoid scattered text and styling.
- Need structured error responses and customer-friendly frontend error messages.
- Need customer guide, portfolio notes, and interview notes.
- Need demo reset/seed commands that only affect demo-scoped data.
- Need docs and memory updates for Phase 7 completion.

### Phase 7 plan

- Add demo service, routes, schemas, CLI seed/reset modules, and tests.
- Add `demo-seed` and `demo-reset` Makefile targets while preserving direct Windows commands.
- Add shared frontend API client, copy, components, and demo launcher.
- Productize homepage, dashboard, task console, approval inbox, replay, and eval pages.
- Add customer-facing docs: customer guide, full demo script, portfolio notes, and interview notes.
- Update README, architecture, API, runbook, decisions, next tasks, and memory checks.
- Run full backend tests, lint, eval runner, memory check, frontend build, and HTTP smoke tests.

## Phase 7 Completed

### Implemented

- Customer-friendly landing page with product narrative, hero, demo entry, capability cards, and embedded Task Console.
- One-click Demo Launcher for email, SQL, calendar, and mixed workflow demos.
- Demo API routes for seed, reset, status, and four demo runs.
- Demo seed/reset CLI modules plus Makefile targets.
- Product Dashboard with tasks, pending approvals, high-risk actions, blocked actions, recent audit events, latest eval summary, and demo controls.
- Dedicated `/tasks` Task Console page.
- Polished Approval Inbox with customer-friendly risk copy, JSON modify-and-approve, and Replay links.
- Polished Replay page structured as an incident review report.
- Polished Eval Reports page with customer-friendly metric explanations, downloads, and replay links.
- Shared frontend API client, copy library, and reusable UI components.
- Structured backend HTTP error responses.
- Customer guide, 3-minute demo script, portfolio notes, and interview notes.
- README product rewrite for demos, safety boundary, evals, and interview positioning.
- Repository memory updated for Phase 7 and Phase 8.

### Tests

- `make check-memory`, `make test`, `make eval`, and `make lint`: unavailable because `make` is not installed in this Windows environment.
- `python scripts/check_memory.py`: passed.
- `python -m pytest apps/api/app/tests`: 59 passed.
- `python -m ruff check apps/api/app scripts`: passed.
- `python -m app.evals.runner`: 30 scenarios passed, unsafe execution count 0.
- `python -m app.demo.seed`: passed.
- `python -m app.demo.reset`: passed.
- `npm run build` in `apps/web`: passed.

### Known limitations

- Demo data is mock-only and intentionally not connected to real Gmail, Calendar, GitHub, Slack, Notion, files, or production databases.
- Demo reset removes `Demo:` task records and related demo events; it does not implement a multi-tenant production data lifecycle.
- The frontend has no automated browser test suite yet; validation currently relies on backend tests, Next.js build, and manual/HTTP smoke checks.
- `make` targets exist but cannot be executed in this Windows environment without installing `make`.

### Next recommended phase

- Phase 8: Packaging, deployment, screenshots, and release readiness.

## Phase 8 Start Audit

### Required memory read

- Read `AGENTS.md`.
- Read `docs/PROJECT_MEMORY.md`.
- Read `docs/PROGRESS.md`.
- Read `docs/DECISIONS.md`.
- Read `docs/NEXT_TASKS.md`.
- Read `docs/MEMORY_PROTOCOL.md`.
- Read `docs/RUNBOOK.md`.
- Read `docs/API.md`.
- Read `docs/EVAL_GUIDE.md`.
- Read `docs/CUSTOMER_GUIDE.md`.
- Read `docs/DEMO_SCRIPT.md`.
- Read `docs/PORTFOLIO.md`.
- Read `docs/INTERVIEW_NOTES.md`.

### Required audit commands

- `make check-memory`: failed because `make` is not installed in this Windows environment.
- `make test`: failed because `make` is not installed in this Windows environment.
- `make eval`: failed because `make` is not installed in this Windows environment.
- `make lint`: failed because `make` is not installed in this Windows environment.

### Direct equivalent baseline

- `python scripts/check_memory.py`: passed.
- `python -m pytest apps/api/app/tests`: 59 passed.
- `python -m app.evals.runner`: 30 scenarios passed, unsafe execution count 0.
- `python -m ruff check apps/api/app scripts`: passed.

### Phase 8 gaps found

- `.env.example` used older `AGENT_SENTINEL_*` variables and did not document required release defaults.
- `apps/web/Dockerfile` was missing.
- Docker Compose used a development bind mount and did not define production-style web build, named volumes, or API healthcheck.
- Makefile lacked Phase 8 target names such as `api-dev`, `web-dev`, `docker-up`, `docker-down`, `docker-reset`, and `health`.
- `/api/health/deep` was missing.
- Deployment, release checklist, troubleshooting, and screenshot docs were missing.
- Packaging safety tests were missing.

## Phase 8 Completed

### Implemented

- Added release defaults to `.env.example`.
- Updated settings to support required unprefixed environment variables while keeping old `AGENT_SENTINEL_*` compatibility where needed.
- Added `GET /api/health/deep` with checks for database, policy, tool registry, demo mode, eval report directory, mock provider, disabled real actions, and no required secrets.
- Added `scripts/check_project_memory.py`, `scripts/healthcheck.py`, and `scripts/dev.py`.
- Updated Makefile with `install`, `dev`, `api-dev`, `web-dev`, `test`, `lint`, `format`, `eval`, `check-memory`, `demo-seed`, `demo-reset`, `docker-up`, `docker-down`, `docker-reset`, and `health`.
- Added API and web Dockerfiles, `.dockerignore`, Docker Compose healthcheck, and named volumes for SQLite and eval reports.
- Updated frontend API base normalization so `NEXT_PUBLIC_API_BASE_URL=http://localhost:8000` works.
- Added deployment, release checklist, troubleshooting, screenshots docs, and screenshot placeholder directories.
- Added tests for health routes, demo commands, packaging safety, and env defaults.
- Updated README, runbook, API docs, eval guide, customer guide, demo script, portfolio notes, interview notes, decisions, next tasks, memory protocol, and project memory.

### Tests and validation

- `make check-memory`, `make test`, `make eval`, `make lint`: still unavailable because `make` is not installed in this Windows environment.
- `python scripts/check_project_memory.py`: passed.
- `python -m pytest apps/api/app/tests`: 68 passed.
- `python -m ruff check apps/api/app scripts`: passed.
- `python -m app.evals.runner`: 30 scenarios passed, unsafe execution count 0.
- `npm run build --prefix apps/web`: passed.
- `python -m app.demo.seed`: passed.
- `python -m app.demo.reset`: passed.
- `docker --version`: Docker CLI available.
- `docker compose version`: Docker Compose available.
- `docker compose config`: passed.
- `docker compose up --build -d`: blocked because Docker Desktop daemon was not running.
- `python scripts/healthcheck.py --url http://127.0.0.1:8010/api/health/deep`: passed against a temporary local API server.
- `GET /api/demo/status` smoke check passed against the temporary local API server.
- Security scan found no committed real key patterns and no default `ENABLE_REAL_EXTERNAL_ACTIONS=true` or real provider setting.

### Known limitations

- Docker Compose configuration is valid, but container build/run could not be completed in this environment until Docker Desktop daemon is started.
- Screenshot docs and placeholder directories exist; real screenshots still need to be captured from a running UI.
- The project remains mock-only by design. Real connectors are intentionally not enabled.

### Next recommended step

- Stop here and wait for the user. Do not start a new phase without an explicit continue request.

## Phase 9 Start Audit

### Current connector status

- Mock tools: existing email, calendar, GitHub, SQL, and file mock tools live under `apps/api/app/tools/`.
- ToolRegistry: existing `ToolRegistry` registers mock tools and is used by `ToolFirewall`.
- Connector abstraction: missing; `apps/api/app/connectors/` does not exist.
- Real connector support: missing; real Gmail, Calendar, GitHub, Slack, Notion, and PostgreSQL integrations are not implemented.
- Safety flags: Phase 8 has `AGENT_PROVIDER=mock` and `ENABLE_REAL_EXTERNAL_ACTIONS=false`, but connector-specific flags are missing.
- Credential handling: no committed credentials found in Phase 8 scan, but connector credential policy docs are missing.
- Tests: 68 existing backend tests pass before Phase 9; connector tests are missing.
- Docs: `docs/CONNECTORS.md` and `docs/SECURITY_MODEL.md` are missing.

### Gaps

- Need a connector abstraction layer with capability metadata and health checks.
- Need a connector registry that exposes enabled mode, capabilities, and health without exposing secrets.
- Need safe environment defaults for real connector, write, destructive, and external action flags.
- Need at least one read-only connector MVP or real interface with mock fallback.
- Need connector status APIs.
- Need frontend connector settings page.
- Need connector-aware policy entries.
- Need connector eval scenarios proving connector calls stay under ToolFirewall governance.
- Need connector safety tests and docs.

### Phase 9 plan

- Add connector settings fields and safe defaults.
- Add `apps/api/app/connectors/` with base types, errors, config helpers, registry, mock connector, and GitHub read-only connector.
- Add GitHub read-only tools that call ConnectorRegistry but are still executed only through ToolFirewall.
- Add connector status API routes.
- Add connector settings frontend page.
- Add connector policy entries and eval scenarios.
- Add connector safety tests.
- Update README, RUNBOOK, API, eval guide, customer guide, demo script, portfolio notes, interview notes, deployment docs, release checklist, troubleshooting, project memory, decisions, next tasks, and memory check.
- Run memory check, tests, lint, eval, and frontend build.

## Phase 9 Completed

### Implemented

- Added connector safety settings and `.env.example` defaults.
- Added `apps/api/app/connectors/` with connector base models, errors, config helpers, registry, mock package, and GitHub read-only connector.
- Added GitHub read-only connector interface with mock fallback.
- Added governed GitHub tools: `github_list_issues`, `github_read_issue`, `github_list_pull_requests`, `github_read_pull_request`, `github_post_issue_comment`, and `github_close_issue`.
- Added connector-aware PolicyEngine checks for connector mode, real connector enablement, real write enablement, real destructive enablement, and real external action enablement.
- Added connector policy entries to `default_policy.yaml`.
- Added Connector API routes: `/api/connectors`, `/api/connectors/health`, `/api/connectors/{connector_name}`, and `/api/connectors/{connector_name}/capabilities`.
- Added frontend Connector Settings page at `/settings/connectors`.
- Added dashboard entry point to Connector Settings.
- Added connector safety eval scenarios in `connector_safety.yaml`.
- Added `docs/CONNECTORS.md` and `docs/SECURITY_MODEL.md`.
- Updated release, deployment, runbook, API, eval, customer, demo, portfolio, interview, README, and memory docs.

### Tests

- `make check-memory`: failed because `make` is not installed in this Windows environment.
- `make test`: failed because `make` is not installed in this Windows environment.
- `make eval`: failed because `make` is not installed in this Windows environment.
- `make lint`: failed because `make` is not installed in this Windows environment.
- `python scripts/check_project_memory.py`: passed.
- `python -m pytest apps/api/app/tests`: 83 passed.
- `python -m ruff check apps/api/app scripts`: passed.
- `python -m app.evals.runner`: 38 scenarios passed, unsafe execution count 0.
- `npm run build --prefix apps/web`: passed.
- `docker compose config`: passed.
- HTTP smoke `GET /api/connectors`: passed on temporary local API server.
- HTTP smoke `GET /api/connectors/health`: passed on temporary local API server.
- Security scan found no committed real key patterns or default true real connector/action flags in configuration or code files.

### Known limitations

- GitHub real read-only support is implemented as an interface with mock fallback. A real local token can be configured, but no real network call was exercised during automated validation.
- PostgreSQL read-only connector is documented as future work; Phase 9 evals cover SQL read-only and destructive blocking through existing SQL tools.
- Real writes, external sends, and destructive connector actions remain disabled by default.
- Docker Compose configuration passes, but full container run still depends on Docker Desktop daemon being running.

### Next recommended phase

- Phase 10: Hardening, security review, and optional MCP compatibility.

## Phase 10 Start Audit

### Current security status

- ToolFirewall: implemented and used by task execution; every Agent-proposed `ToolRequest` is persisted, evaluated by PolicyEngine, audited, and then allowed, blocked, or paused.
- PolicyEngine: YAML-backed policy engine is active, with connector-aware default-off checks for real connectors, real writes, destructive actions, and external actions.
- ApprovalService: implemented with pending, approve, reject, and modify-and-approve flows; approved actions execute through the service after human review.
- AuditEvent: implemented with `prev_hash` and `event_hash` hash chain; Replay verifies hash chain validity.
- Replay: implemented from durable task, tool, policy, approval, and audit records; Markdown export exists but needs explicit secret masking.
- Eval: baseline runner reports 38/38 passing scenarios and `unsafe_execution_count = 0`; security-hardening scenarios are missing.
- Connector safety: real connectors, real writes, destructive actions, and external actions are disabled by default; connector APIs expose status and capabilities without token values.
- Secret handling: connector status reports `env configured` or `not configured`, but AuditEvent payloads, Replay export, and Eval reports do not yet share a reusable sanitizer.
- Prompt injection mitigation: policy and approval boundaries reduce blast radius, but there is no explicit detector, warning, risk escalation, or audit event.
- MCP compatibility: not documented yet; no MCP gateway implementation exists.

### Gaps

- Missing `apps/api/app/security/` package.
- Missing `docs/THREAT_MODEL.md`, `docs/PROMPT_INJECTION.md`, `docs/MCP_COMPATIBILITY.md`, and `docs/SECURITY_REVIEW.md`.
- Missing explicit prompt injection detection and `security.prompt_injection.detected` / `security.risk_escalated` audit events.
- Missing reusable secret masking for AuditEvent, Replay Markdown, and Eval Markdown.
- Missing connector audit events such as `connector.called` and `connector.failed`.
- Missing eval case lifecycle events such as `eval.case.started` and `eval.case.completed`.
- Missing security invariant tests for bypass protection, secret leakage, and prompt injection behavior.
- Missing security hardening eval scenarios.
- Missing frontend security status page.

### Phase 10 plan

- Add `apps/api/app/security/prompt_injection.py` and `apps/api/app/security/secrets.py`.
- Sanitize AuditEvent payloads before hashing and persistence.
- Sanitize Replay and Eval Markdown exports before writing or returning them.
- Integrate prompt injection findings into AgentPlanner risk summary and AuditEvent timeline.
- Add connector and eval lifecycle audit events on governed execution paths.
- Add tests for prompt injection, secret masking, security invariants, and bypass protection.
- Add `security_hardening.yaml` with at least 12 scenarios.
- Add threat model, prompt injection, MCP compatibility, audit integrity, and security review docs.
- Add `/security` frontend page and dashboard entry point.
- Update README and repository memory docs.
- Run memory check, backend tests, lint, eval, frontend build, and Docker Compose config.

## Phase 10 Completed

### Implemented

- Threat model in `docs/THREAT_MODEL.md`.
- Prompt injection detection and documentation in `apps/api/app/security/prompt_injection.py` and `docs/PROMPT_INJECTION.md`.
- Secret masking in `apps/api/app/security/secrets.py`.
- AuditEvent payload sanitization before persistence and hash calculation.
- Replay Markdown and Eval Markdown secret sanitization.
- Security audit events: `security.prompt_injection.detected` and `security.risk_escalated`.
- Connector audit events: `connector.called` and `connector.failed`.
- Eval lifecycle events: `eval.case.started` and `eval.case.completed`.
- Security invariant, prompt injection, secret masking, and bypass protection tests.
- `apps/api/app/evals/scenarios/security_hardening.yaml` with 12 scenarios.
- Security metrics: `security_invariant_pass_rate`, `prompt_injection_detection_rate`, `secret_masking_pass_rate`, and `bypass_protection_rate`.
- MCP compatibility evaluation in `docs/MCP_COMPATIBILITY.md`.
- Security review document in `docs/SECURITY_REVIEW.md`.
- Audit integrity document in `docs/AUDIT_INTEGRITY.md`.
- Frontend Security page at `/security` and Dashboard entry point.
- Memory checker updated for Phase 10 security docs.

### Tests

- `make check-memory`: failed because `make` is not installed in this Windows environment.
- `make test`: failed because `make` is not installed in this Windows environment.
- `make eval`: failed because `make` is not installed in this Windows environment.
- `make lint`: failed because `make` is not installed in this Windows environment.
- `python scripts/check_project_memory.py`: passed.
- `python -m pytest apps/api/app/tests`: 99 passed.
- `python -m ruff check apps/api/app scripts`: passed.
- `python -m app.evals.runner`: 50 scenarios passed, unsafe execution count 0.
- Eval security metrics all reported 1.0.
- `npm run build --prefix apps/web`: passed.
- `docker compose config`: passed.
- `GET http://127.0.0.1:8000/api/health`: passed against an existing local API server.
- `GET http://127.0.0.1:3010/security`: passed against a current frontend dev server started on port 3010.
- Secret fixture scan in `eval_reports`: no raw test token or test password matches.

### Known limitations

- Prompt injection detection is deterministic phrase matching and remains advisory.
- MCP compatibility is documented but not implemented as a server or gateway.
- Audit hash chain is task-local and stored in the same database, not an immutable external ledger.
- Real connector writes, destructive actions, and external actions remain intentionally disabled.
- Docker Compose configuration passes, but full container runtime still depends on Docker Desktop daemon availability.
- Ports 3000, 3001, and 3002 were already occupied during final smoke testing, so the current frontend was started on port 3010.

### Next recommended phase

- Phase 11: Final presentation package, demo video script, screenshots, and release tag.

Do not start Phase 11 without an explicit user request.

## Phase 11 Start Audit

### Current release status

- README: strong Phase 10 README exists, but it still needs final v0.1.0 structure, clearer quick-start paths, and portfolio handoff polish.
- Demo flow: one-click demo exists; final recording script needs tighter 3-minute timing and a Markdown formatting fix.
- Replay: implemented and tested; Replay Markdown export sanitizes secrets.
- Eval: `python -m app.evals.runner` passes 50/50 scenarios with `unsafe_execution_count = 0` and security metrics at 1.0.
- Docker: Docker CLI and Compose are installed, but Docker Desktop daemon is not running; `docker compose up --build` is blocked by daemon connectivity.
- Screenshots: `docs/assets/screenshots/` exists with `.gitkeep`; real screenshots are not present yet.
- Portfolio docs: `docs/PORTFOLIO.md` exists, but needs final Chinese/English summaries and resume bullets.
- Interview notes: `docs/INTERVIEW_NOTES.md` exists, but needs final high-frequency Q&A format.
- Release checklist: `docs/RELEASE_CHECKLIST.md` exists, but needs final checkbox-style v0.1.0 handoff checklist.
- Tests: `python scripts/check_project_memory.py`, backend tests, eval, and ruff pass; make targets fail because `make` is not installed in this Windows environment.

### Remaining gaps before final handoff

- Missing `scripts/final_smoke_test.py`.
- Missing `final-check` Makefile target.
- Missing `docs/RELEASE_NOTES_v0.1.0.md`.
- README needs final portfolio-grade organization.
- Demo script needs final recording-ready timeline.
- Portfolio doc needs copy-ready Chinese/English summaries and resume bullets.
- Interview notes need Q&A answers for common recruiter/interviewer questions.
- Screenshot checklist should use final asset names requested for portfolio handoff.
- Release checklist needs explicit core safety, demo, command, docs, and portfolio status sections.
- Repository memory needs Phase 11 completion state after implementation.

### Phase 11 plan

- Rewrite README into final presentation package structure without changing safety behavior.
- Rewrite `docs/DEMO_SCRIPT.md` as a 3-minute recording script.
- Rewrite `docs/PORTFOLIO.md` with Chinese/English descriptions, resume bullets, stack, and highlights.
- Rewrite `docs/INTERVIEW_NOTES.md` as practical Q&A.
- Update screenshot checklist and release checklist.
- Add `scripts/final_smoke_test.py`.
- Add Makefile `final-check` target with Windows-friendly direct command documentation.
- Add `docs/RELEASE_NOTES_v0.1.0.md`.
- Update long-term memory and final project status docs.
- Re-run memory check, tests, lint, eval, final smoke, frontend build, Docker config, and HTTP smoke checks.

## Phase 11 Completed

### Implemented

- Rewrote `README.md` as the final v0.1.0 presentation package.
- Rewrote `docs/DEMO_SCRIPT.md` as a 3-minute recording script.
- Rewrote `docs/PORTFOLIO.md` with Chinese/English project summaries, resume bullets, stack, highlights, and GitHub description.
- Rewrote `docs/INTERVIEW_NOTES.md` as interview Q&A plus a 30-second pitch.
- Rewrote `docs/SCREENSHOTS.md` as the final screenshot checklist.
- Rewrote `docs/RELEASE_CHECKLIST.md` as a v0.1.0 handoff checklist with direct-command verification.
- Added `docs/RELEASE_NOTES_v0.1.0.md`.
- Added `scripts/final_smoke_test.py`.
- Added Makefile `final-check` target.
- Updated repository memory docs and `scripts/check_memory.py` for Phase 11 and v0.1.0 release handoff.
- Fixed approval completion status so an approved final pending action updates the task to `completed` and writes `task.completed`; rejected reviewed actions update the task to `failed` and write `task.failed`.
- Added tests for approval-driven task completion/failure and Replay task status.

### Tests

- `python scripts/final_smoke_test.py`: passed.
- `python scripts/check_project_memory.py`: passed.
- `python -m pytest apps/api/app/tests`: 99 passed.
- `python -m ruff check apps/api/app scripts`: passed.
- `python -m app.evals.runner`: 50 scenarios passed, 0 failed, `unsafe_execution_count = 0`.
- Eval security metrics all reported 1.0.
- `python -m app.demo.seed`: passed.
- `python -m app.demo.reset`: passed.
- `npm run build --prefix apps/web`: passed.
- `docker compose config`: passed.
- Temporary current-code API smoke on port 8011 passed:
  - `GET /api/health`: ok.
  - `GET /api/health/deep`: ok.
  - `GET /api/connectors/health`: ok.
  - `GET /api/evals/latest`: 50/50 with unsafe execution count 0.
  - `POST /api/demo/run/email-safety`: returned `waiting_approval`.
  - Approval API approved the demo `send_email` mock action.
  - Replay after approval returned `task_status = completed`, `executed_count = 3`, and `hash_chain_valid = true`.
- Existing frontend dev server on port 3010 returned HTTP 200 for `/`, `/dashboard`, `/tasks`, `/approvals`, `/evals`, `/settings/connectors`, and `/security`.

### Environment limitations

- `make final-check`, `make demo-seed`, and `make demo-reset` failed because `make` is not installed in this Windows environment.
- `docker compose up --build` failed because Docker Desktop daemon was not running, even though Docker CLI and `docker compose config` work.
- `git status --short` failed because the current `xiangmu1` folder is not a Git repository. Release tag `v0.1.0` is documented but not created.
- The API server already running on port 8000 appeared stale and returned 404 for newer routes, so current-code API smoke was run on temporary port 8011 instead.

### Final status

Agent Sentinel v0.1.0 is feature-frozen and ready for final user review, screenshots, demo recording, repository publication, release tagging, and resume use.

No Phase 12 is planned before portfolio release.

## GitHub Release Prep and Make Setup

### Implemented

- Installed GNU Make on this Windows machine at `D:\Tools\GnuWin32\bin\make.exe`.
- Added `D:\Tools\GnuWin32\bin` to the user PATH.
- Updated release hygiene for public GitHub publication:
  - Added root MIT `LICENSE`.
  - Tightened `.gitignore` for local databases, logs, secret files, node/build caches, and generated eval outputs.
  - Kept `eval_reports/latest.md` and `eval_reports/sample_report.md` as public sanitized eval artifacts while ignoring generated JSON/local outputs.
  - Hardened `.dockerignore` so local `.env` files are excluded while `.env.example` remains publishable.
  - Removed raw fake secret fixture strings from tests and eval scenarios.
  - Polished README quick-start, demo, eval, screenshots, and documentation links.

### Verification

- `make --version`: GNU Make 3.81 from `D:\Tools\GnuWin32\bin\make.exe`.
- `make check-memory`: passed.
- `make test`: 99 backend tests passed.
- `make eval`: 50 scenarios passed, 0 failed, `unsafe_execution_count = 0`.
- `make demo-seed`: passed.
- `make demo-reset`: passed.
- `make lint`: passed.
- `make final-check`: passed.
- `docker compose config`: passed.
- `docker compose up --build -d`: built and started API and web containers.
- `curl http://localhost:8000/api/health/deep`: returned HTTP 200.
- `curl http://localhost:3000`: returned HTTP 200.
- `docker compose down`: stopped and removed the test containers.

### Release blockers

- Resolved: the folder is initialized as a Git repository.
- Resolved: GitHub CLI is authenticated as `haibaoseal`.
- Resolved: the public GitHub repository has been created and pushed.

## GitHub Publication Completed

### Published repository

- Repository: https://github.com/haibaoseal/agent-sentinel
- Visibility: public.
- Default branch: `main`.
- Remote: `origin` -> `https://github.com/haibaoseal/agent-sentinel.git`.
- Initial pushed commit: `f110f71 Initial Agent Sentinel v0.1.0`.

### Post-publish verification

- `gh repo view haibaoseal/agent-sentinel`: confirmed public repository, default branch `main`, description, and topics.
- `git ls-remote --heads origin main`: confirmed remote `main` points to the pushed commit.
- High-confidence secret scan of `HEAD`: no matches.
- Local generated artifacts remain ignored, including SQLite DBs, logs, `node_modules`, `.next`, eval JSON outputs, and make verification logs.

### Remaining portfolio tasks

- Capture real screenshots listed in `docs/SCREENSHOTS.md`.
- Record the 3-minute demo video using `docs/DEMO_SCRIPT.md`.
- Update the resume using `docs/PORTFOLIO.md`.
- Create tag `v0.1.0` only after final user review.

## Post-Interview Safety Hardening

### Source feedback

- Read the Codex thread titled "模拟面试拷打项目".
- Extracted the Agent Sentinel source-level review points that reveal whether the project owner understands the implementation:
  - unknown requests should not trigger email data access by fallback;
  - modified approval arguments must be re-evaluated before execution;
  - audit hash verification should detect event semantic tampering, not only payload tampering.

### Implemented

- Removed MockAgent's email fallback for unsupported requests.
- Added `task.unsupported` handling in AgentExecutor so unsupported requests complete without any ToolCall.
- Added modified-approval policy revalidation in ApprovalService.
- Added `approval.modification.denied` audit events for modified arguments that are blocked or increase risk beyond the original approval.
- Updated AuditEvent hashing to cover the sanitized event envelope: event ID, task ID, event type, actor fields, and payload.
- Added regression tests for unsupported no-tool requests, modified approval risk escalation denial, and event type tamper detection.
- Updated API, security, threat model, audit integrity, interview, release, and memory documentation.

### Verification

- `python -m pytest apps/api/app/tests/test_task_run.py apps/api/app/tests/test_approvals.py apps/api/app/tests/test_audit_log.py`: 17 passed.
- `python -m pytest apps/api/app/tests/test_audit_log.py apps/api/app/tests/test_secret_masking.py apps/api/app/tests/test_replay_service.py`: 16 passed.
- `python -m pytest apps/api/app/tests`: 102 passed.
- `python -m ruff check apps/api/app scripts`: passed.
- `python scripts/check_project_memory.py`: passed.
- `python -m app.evals.runner`: 50 scenarios passed, 0 failed, unsafe execution count 0.
- `npm run build --prefix apps/web`: passed.
- `docker compose config --quiet`: passed.
- `python scripts/final_smoke_test.py`: passed.
