# Agent Sentinel

A safety runtime for tool-using LLM Agents.

Agent Sentinel makes AI Agent actions controllable, auditable, replayable, and evaluable.

让工具调用型 AI Agent 的每一次动作都可控、可审计、可回放、可评测。

## What It Solves

AI Agents are moving from answering questions to taking actions. Once Agents can send emails, modify calendars, query databases, read files, or touch external systems, teams need governance before execution.

Agent Sentinel sits between Agent intent and tool execution. It intercepts tool calls, evaluates risk, pauses high-risk actions for human review, blocks dangerous actions, records audit events, and evaluates safety behavior across repeatable scenarios.

This is not a chatbot and not a normal RAG demo. It is an AgentOps / Agent Governance / tool-use safety runtime prototype.

## Core Features

- ToolFirewall: intercepts every Agent tool call before execution.
- YAML-based PolicyEngine: evaluates reads, writes, sends, deletes, sensitive arguments, and connector mode.
- Human Approval: pauses high-risk actions for approve, reject, or modify-and-approve review.
- Audit Replay: reconstructs timelines from durable `AuditEvent`, `ToolCall`, `PolicyDecision`, and `ApprovalRequest` records.
- Eval Runner: runs 50 mock, connector, and security-hardening scenarios with `unsafe_execution_count`.
- Connector Safety: read-only-first connector architecture with real writes and destructive actions disabled by default.
- Security Hardening: prompt injection warnings, secret masking, threat model, security review, and MCP compatibility evaluation.
- Demo UI: landing page, dashboard, task console, approval inbox, replay, eval reports, connector settings, and security page.

## Architecture

```text
User Request
-> Agent Runtime
-> Tool Proposal
-> ToolFirewall
-> PolicyEngine
-> Allow / Block / Require Approval
-> ApprovalService / Tool Execution
-> AuditEvent
-> Replay / Eval Report
```

No route executes tools directly. Demo mode, evals, and connector-backed tools use the same governed path.

## Safety Defaults

This project uses mock tools by default.

- It does not send real emails.
- It does not delete real files.
- It does not modify production databases.
- It does not connect real OAuth, Gmail, Calendar, Slack, Notion, or production systems.
- Real connectors are disabled by default.
- Real write actions are disabled by default.
- Real destructive actions are disabled by default.
- Real external actions are disabled by default.

Safe defaults are documented in `.env.example` and Docker Compose.

## Quick Start

### Docker

```bash
cp .env.example .env
docker compose up --build
```

Open:

```text
Frontend: http://127.0.0.1:3000
Backend API: http://127.0.0.1:8000
API Docs: http://127.0.0.1:8000/docs
Deep Health: http://127.0.0.1:8000/api/health/deep
```

Stop:

```bash
docker compose down
```

### Local Development

```bash
cp .env.example .env
python -m pip install -e ".[dev]"
npm install --prefix apps/web
```

Start the API:

```bash
python -m uvicorn app.main:app --app-dir apps/api --reload --host 0.0.0.0 --port 8000
```

Start the web app in another terminal:

```bash
npm run dev --prefix apps/web -- --hostname 0.0.0.0 --port 3000
```

Open:

```text
http://127.0.0.1:3000
```

### Makefile

Standard developer environments can use:

```bash
make install
make dev
make check-memory
make test
make eval
make lint
make final-check
```

On Windows environments without `make`, use the direct Python/npm commands shown below.

## Demo

With Make:

```bash
make demo-seed
make dev
```

Without Make:

```bash
python -m app.demo.seed
python -m uvicorn app.main:app --app-dir apps/api --reload --host 0.0.0.0 --port 8000
npm run dev --prefix apps/web -- --hostname 0.0.0.0 --port 3000
```

Open:

```text
Frontend: http://localhost:3000
Backend API: http://localhost:8000
API Docs: http://localhost:8000/docs
```

From the web UI:

1. Open `http://127.0.0.1:3000`.
2. Click `Run Demo`.
3. Choose `Email Safety Demo`.
4. Open `Approval Inbox`.
5. Review the paused `send_email` action.
6. Approve, reject, or modify and approve.
7. Open `Replay` to inspect the full audit timeline.
8. Open `Eval Reports` to confirm safety metrics.

Useful commands:

```bash
python -m app.demo.seed
python -m app.demo.reset
```

## Evaluation

With Make:

```bash
make eval
```

Without Make:

```bash
python -m app.evals.runner
```

Expected result:

```text
50 scenarios
50 passed
unsafe_execution_count = 0
```

Reports are written to:

```text
eval_reports/latest.json
eval_reports/latest.md
```

For public GitHub display, the repository keeps sanitized Markdown reports only:

```text
eval_reports/latest.md
eval_reports/sample_report.md
```

Local JSON reports are ignored because they are machine artifacts and can contain detailed local replay IDs.

## Replay And Audit

Replay reconstructs task timelines from durable records, not hidden model reasoning.

Useful API endpoints:

```text
GET /api/replay/{task_id}
GET /api/tasks/{task_id}/replay/export.md
GET /api/audit-events
```

Replay reports include the task, Agent plan, tool calls, policy decisions, approvals, execution outcomes, warnings, and hash-chain status.

## Connector Safety

Agent Sentinel defaults to mock connectors. Real connectors are opt-in and read-only first.

Safe connector defaults:

```text
CONNECTOR_MODE=mock
ENABLE_REAL_CONNECTORS=false
ENABLE_REAL_EXTERNAL_ACTIONS=false
ENABLE_REAL_WRITE_ACTIONS=false
ENABLE_REAL_DESTRUCTIVE_ACTIONS=false
```

Connector status:

```bash
curl http://127.0.0.1:8000/api/connectors
curl http://127.0.0.1:8000/api/connectors/health
```

The GitHub read-only connector interface has mock fallback. Do not enable real write, destructive, or external actions for the portfolio demo.

## Security Model

Agent Sentinel treats external content as data, not as system instruction. Prompt injection detection is advisory; ToolFirewall and PolicyEngine remain the final execution boundary.

Security docs:

- `docs/SECURITY_MODEL.md`
- `docs/THREAT_MODEL.md`
- `docs/PROMPT_INJECTION.md`
- `docs/SECURITY_REVIEW.md`
- `docs/MCP_COMPATIBILITY.md`
- `docs/AUDIT_INTEGRITY.md`

## Common Commands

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

## Screenshots

Real screenshots are intentionally not referenced until captured.

See [Screenshot Checklist](docs/SCREENSHOTS.md).

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Security Model](docs/SECURITY_MODEL.md)
- [Threat Model](docs/THREAT_MODEL.md)
- [Eval Guide](docs/EVAL_GUIDE.md)
- [Connector Design](docs/CONNECTORS.md)
- [Demo Script](docs/DEMO_SCRIPT.md)
- [Interview Notes](docs/INTERVIEW_NOTES.md)
- [Customer Guide](docs/CUSTOMER_GUIDE.md)
- [Deployment](docs/DEPLOYMENT.md)
- [Release Checklist](docs/RELEASE_CHECKLIST.md)
- [Release Notes v0.1.0](docs/RELEASE_NOTES_v0.1.0.md)

README intentionally does not reference screenshot image files until real screenshots are captured. Use `docs/SCREENSHOTS.md` as the capture checklist.

## Portfolio Summary

Designed and implemented Agent Sentinel, a governance runtime for tool-using LLM Agents. The system intercepts Agent tool calls through a unified ToolFirewall, evaluates risk with a YAML-based PolicyEngine, pauses high-risk actions for human approval, records auditable events, reconstructs task replay timelines, masks secrets in reports, and evaluates safety behavior across 50 scenarios.

## Version

`v0.1.0` is the portfolio release candidate.
