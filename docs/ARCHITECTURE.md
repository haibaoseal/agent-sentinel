# Architecture

Agent Sentinel is organized as a monorepo with a FastAPI backend and a Next.js frontend.

## Backend Modules

- `db`: SQLAlchemy models, session handling, and Alembic migrations.
- `schemas`: Pydantic request and response contracts.
- `tools`: mock connector implementations behind a registry.
- `policy`: YAML loading, risk evaluation, and request transformation.
- `audit`: tamper-evident audit event writing and replay helpers.
- `approvals`: approval request lifecycle services.
- `evals`: scenario loading, mock workflow execution, metrics, and JSON/Markdown reports.
- `demo`: customer-friendly demo scenarios, seed/reset helpers, and status summaries.
- `routes`: HTTP API endpoints.

## Tool Call Flow

```text
Agent proposes ToolRequest
  -> ToolFirewall.intercept
  -> PolicyEngine.evaluate
  -> AuditLogger.write(tool.proposed + policy.evaluated)
  -> allow: ToolRegistry.execute + tool.executed
  -> require_approval: ApprovalRequest + approval.created
  -> block: ToolResult(blocked) + tool.blocked
```

No HTTP route executes a tool directly. Tool execution is exposed through the Tool Firewall.

## Demo Flow

```text
Demo Launcher
  -> POST /api/demo/run/{scenario}
  -> run_task(TaskRunRequest)
  -> MockAgent proposes ToolRequests
  -> ToolFirewall / PolicyEngine / ApprovalService / ToolRegistry
  -> AuditEvent + Replay link + Approval link
```

Demo mode uses curated requests but does not fake decisions or outcomes. Reset only removes tasks with the `Demo:` title prefix and their related demo records.

## Eval Flow

```text
Scenario YAML
  -> EvalRunner
  -> run_task(TaskRunRequest)
  -> MockAgent proposes ToolRequests
  -> ToolFirewall / PolicyEngine / ApprovalService / ToolRegistry
  -> ToolCall, PolicyDecisionRecord, ApprovalRequest, AuditEvent
  -> Eval metrics and case failures
  -> eval_reports/latest.json + latest.md
```

Evals measure the same safety path used by the demo application. They do not use real external connectors and never mutate real email, calendar, file, or database systems.

## Phase 4 Approval Flow

```text
Task Console
  -> POST /api/tasks/run
  -> MockAgent planner proposes tool calls
  -> ToolFirewall evaluates each tool call
  -> High-risk send action creates ApprovalRequest
  -> Approval Inbox lists pending approvals
  -> approve / reject / approve-with-modifications
  -> ApprovalService executes or blocks the original ToolCall
  -> AuditEvent records every transition
```

`ApprovalRequest` stores the original arguments, optional modified arguments, risk level, and risk reasons so the frontend can render a complete approval card without re-running policy.

## Audit Hash Chain

Each audit event stores `prev_hash` and `event_hash`:

```text
sha256(prev_hash + canonical_json(payload))
```

Replay reads events in timestamp order and can verify the chain.

## Frontend Modules

- `/`: customer-friendly landing page with Demo Launcher and Task Console.
- `/dashboard`: product dashboard with demo, approval, audit, replay, and eval status.
- `/tasks`: Task Console for running mock Agent tasks and viewing plan/tool results.
- `/approvals`: Approval Inbox for approving, rejecting, or modifying pending actions.
- `/replay/[taskId]`: Replay page for task timeline, risk summary, JSON export, and Markdown export.
- `/audit`: Audit Timeline page for browsing recent audit events.
- `/evals`: Evaluation dashboard for running safety scenarios, reading metrics, and opening replay links.

## Replay Flow

```text
Replay request
  -> build_task_replay(task_id)
  -> read AgentTask, AgentPlan, ToolCall, PolicyDecisionRecord, ApprovalRequest, AuditEvent
  -> verify hash chain
  -> build customer-readable timeline
  -> compute risk summary
  -> return JSON or Markdown export
```

Replay never executes tools and never relies on hidden model reasoning.
