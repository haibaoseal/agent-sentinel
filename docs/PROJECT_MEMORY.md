# Project Memory

## Product

Agent Sentinel is a safety runtime and governance console for AI Agents. It demonstrates how tool calls can be intercepted, evaluated, approved, audited, and replayed before connecting Agents to real external systems.

## Completed Phases

- Phase 0-3: project skeleton, FastAPI backend, Next.js frontend, SQLAlchemy models, mock tools, PolicyEngine, ToolFirewall, audit hash chain, and policy eval runner.
- Phase 4: human-in-the-loop approval flow, `POST /api/tasks/run`, Approval Inbox, approval/reject/modify-and-approve APIs, and expanded audit events.
- Phase 5: Replay service, Replay JSON/Markdown exports, Audit Timeline API, Replay page, Audit page, and task-to-replay navigation.
- Phase 6: structured Agent evaluation suite, 30 mock workflow scenarios, task-running EvalRunner, safety metrics, JSON/Markdown reports, Eval APIs, and `/evals` frontend page.
- Phase 7: customer-friendly landing page, dashboard, one-click demo mode, demo seed/reset commands, polished approval/replay/eval UI, customer guide, demo script, portfolio notes, and interview notes.
- Phase 8: release packaging with API and web Dockerfiles, Docker Compose, `.env.example`, Makefile release targets, deep health checks, deployment docs, release checklist, troubleshooting guide, screenshot placeholders, and packaging safety tests.
- Phase 9: connector abstraction, ConnectorRegistry, safe real connector flags, GitHub read-only connector interface with mock fallback, connector status APIs, connector settings UI, connector policy checks, connector eval scenarios, connector docs, and security model docs.
- Phase 10: threat model, prompt injection detector, security risk audit events, AuditEvent secret masking, Replay/Eval Markdown sanitization, connector/eval audit events, 12 security-hardening eval scenarios, security invariant tests, Security page, security review docs, audit integrity docs, and MCP compatibility evaluation.
- Phase 11: final v0.1.0 README, 3-minute demo script, portfolio summary, interview Q&A, screenshot checklist, release checklist, release notes, final smoke test script, Makefile `final-check` target, and repository memory handoff.

## Current Architecture

- Backend: FastAPI, Pydantic v2, SQLAlchemy 2.x, SQLite.
- Frontend: Next.js, React, TypeScript, Tailwind.
- Tool safety: `ToolFirewall -> PolicyEngine -> ApprovalService / ToolRegistry`.
- Mock tools: email, calendar, GitHub, SQL, file.
- Audit: `AuditEvent` with hash chain.
- Security: deterministic prompt injection detection, advisory risk escalation, secret masking, and security review docs.
- Evals: YAML scenarios -> MockAgent task runs -> ToolFirewall/PolicyEngine/ApprovalService -> metrics and reports.
- Demo mode: curated user requests -> existing `run_task` path -> replay and approval links. Demo reset only removes `Demo:` scoped task data.
- Packaging: Docker Compose runs `api` and `web`, stores SQLite data in a named volume, stores eval reports in a named volume, and defaults to `AGENT_PROVIDER=mock` plus `ENABLE_REAL_EXTERNAL_ACTIONS=false`.
- Connectors: tools remain Agent-facing; connectors are implementation details behind tools. Real connectors default to disabled, GitHub read-only can be enabled locally, and write/destructive/external real actions remain disabled.
- MCP compatibility: documented as future gateway/wrapper design; MCP calls must become governed ToolRequests.
- Release handoff: v0.1.0 is feature-frozen for portfolio use. `docs/RELEASE_NOTES_v0.1.0.md`, `scripts/final_smoke_test.py`, `docs/PORTFOLIO.md`, and `docs/DEMO_SCRIPT.md` are the primary handoff assets.
- Local Windows tooling: GNU Make is installed at `D:\Tools\GnuWin32\bin\make.exe` and was added to the user PATH during GitHub release prep.
- GitHub publication: the public repository is https://github.com/haibaoseal/agent-sentinel on branch `main`. Local generated databases, logs, node/build caches, and eval JSON outputs are ignored; sanitized eval Markdown reports remain publishable. Do not enable real write, destructive, or external connector actions before portfolio release.
- Interview hardening: after mock-interview review, unsupported requests no longer fall back to email tools, modified approvals are re-evaluated by PolicyEngine before execution, and AuditEvent hash verification covers the sanitized event envelope rather than only payload JSON.

## Current Demo

1. User runs an email task in Task Console.
2. `read_email` and `create_email_draft` execute.
3. `send_email` becomes a pending approval.
4. User approves, rejects, or modifies before approval.
5. Audit events record the flow.
6. Replay page reconstructs the full timeline from durable records.
7. Markdown report can be exported for customers or interviewers.
8. Eval page runs 50 safety, connector, and security-hardening scenarios and links every case back to Replay.
9. Demo Launcher runs email, SQL, calendar, or mixed workflow demos without real external actions.
10. `/api/health/deep` verifies database, policy, registry, demo mode, eval report writability, mock provider, and disabled real actions.
11. `/settings/connectors` shows connector mode, safe defaults, capabilities, and disabled real actions.
12. Eval page now covers 50 scenarios including connector and security hardening.
13. `/security` shows safe defaults, connector safety, latest security eval metrics, known limitations, and security docs.
14. Final demo script is timed for a 3-minute recording.
15. Portfolio and interview docs contain copy-ready Chinese/English project summaries and resume bullets.

## Current Phase

Phase 11 completed. Agent Sentinel v0.1.0 is published at https://github.com/haibaoseal/agent-sentinel and has received post-interview safety hardening for unsupported requests, modified approval revalidation, and audit envelope hashing. It is ready for final user review, screenshots, demo recording, release tagging, and resume use.

No Phase 12 is planned before portfolio release. Optional future work should wait until after screenshots, demo video, GitHub publication, and internship applications.
