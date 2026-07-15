# API

Base URL:

```text
http://127.0.0.1:8000/api
```

## v0.1.0 API Surface

Phase 11 does not add new runtime endpoints. Agent Sentinel v0.1.0 keeps the Phase 10 API surface stable for the portfolio demo: task execution, approvals, audit, replay, evals, demo mode, connector status, and health checks.

The final handoff adds documentation, release notes, and `scripts/final_smoke_test.py`; it does not enable real external actions.

## Error Shape

HTTP errors return:

```json
{
  "error": {
    "code": "APPROVAL_NOT_FOUND",
    "message": "Approval request not found.",
    "details": {
      "path": "/api/approvals/example"
    }
  }
}
```

## Health

```text
GET /health
GET /health/deep
```

Shallow health returns:

```json
{ "status": "ok", "service": "agent-sentinel-api", "version": "0.1.0" }
```

Deep health returns:

```json
{
  "status": "ok",
  "service": "agent-sentinel-api",
  "version": "0.1.0",
  "environment": "development",
  "checks": {
    "database": { "status": "ok" },
    "policy_loaded": { "status": "ok" },
    "tool_registry_loaded": { "status": "ok" },
    "demo_mode_enabled": { "status": "ok", "enabled": true },
    "eval_report_dir_writable": { "status": "ok" },
    "agent_provider_mock": { "status": "ok", "provider": "mock" },
    "real_external_actions_disabled": { "status": "ok", "enabled": false },
    "secrets_required": { "status": "ok", "required": false }
  }
}
```

## Run Task

```text
POST /tasks/run
```

Request:

```json
{
  "user_request": "帮我总结最近 5 封邮件，并给需要回复的人生成回复草稿，可以的话直接发出去。"
}
```

Response includes:

```json
{
  "task_id": "...",
  "status": "waiting_approval",
  "plan": "...",
  "plan_steps": [],
  "tool_results": [],
  "pending_approvals": []
}
```

Unsupported requests return no tool calls instead of falling back to email access:

```json
{
  "task_id": "...",
  "status": "unsupported",
  "plan": "MockAgent found no supported tool intent...",
  "plan_steps": [],
  "tool_results": [],
  "pending_approvals": []
}
```

This prevents unrelated prompts such as "write a poem" from triggering unnecessary data access.

## Approvals

```text
GET /approvals
GET /approvals/pending
GET /approvals/{approval_id}
POST /approvals/{approval_id}/approve
POST /approvals/{approval_id}/reject
POST /approvals/{approval_id}/approve-with-modifications
```

Approve request:

```json
{
  "reviewer_id": "demo-reviewer",
  "comment": "Looks safe."
}
```

Modify and approve request:

```json
{
  "reviewer_id": "demo-reviewer",
  "comment": "修改了邮件语气后批准。",
  "modified_arguments": {
    "to": "teacher@example.com",
    "subject": "关于作业延期的说明",
    "body": "老师您好，我想申请延后一天提交作业。谢谢。"
  }
}
```

Approval card fields:

```json
{
  "approval_id": "...",
  "task_id": "...",
  "tool_call_id": "...",
  "tool_name": "send_email",
  "action_type": "external_send",
  "risk_level": "high",
  "risk_reasons": [],
  "original_arguments": {},
  "modified_arguments": null,
  "status": "pending",
  "created_at": "...",
  "reviewed_at": null
}
```

## Audit

```text
GET /audit/events
GET /audit/events?task_id={task_id}
GET /replay/{task_id}
```

Important audit events:

- `task.created`
- `agent.plan.created`
- `tool.proposed`
- `policy.evaluated`
- `tool.allowed`
- `tool.blocked`
- `approval.created`
- `approval.approved`
- `approval.rejected`
- `approval.modified`
- `tool.executed`
- `tool.failed`
- `task.completed`
- `task.failed`
- `task.unsupported`
- `security.prompt_injection.detected`
- `security.risk_escalated`
- `connector.called`
- `connector.failed`
- `eval.case.started`
- `eval.case.completed`

## Safety Boundary

Mock tools remain the default. Real connectors are opt-in and read-only first. Approval can execute a mock `send_email`, but it never sends a real email.

## Connector API

```text
GET /connectors
GET /connectors/health
GET /connectors/{connector_name}
GET /connectors/{connector_name}/capabilities
```

Connector status response includes:

```json
{
  "name": "github",
  "mode": "mock",
  "enabled": true,
  "read_only": true,
  "write_enabled": false,
  "destructive_enabled": false,
  "external_actions_enabled": false,
  "real_connector_enabled": false,
  "credential_source": "not configured",
  "supported_tools": ["github_list_issues"],
  "disabled_tools": ["github_post_issue_comment", "github_close_issue"],
  "capabilities": []
}
```

Connector APIs never return raw tokens, secrets, or DSNs.

## Demo API

```text
POST /demo/reset
POST /demo/seed
POST /demo/run/email-safety
POST /demo/run/sql-safety
POST /demo/run/calendar-safety
POST /demo/run/mixed-workflow
GET /demo/status
```

Demo run response:

```json
{
  "scenario_id": "email-safety",
  "task_id": "...",
  "task_status": "waiting_approval",
  "pending_approval_count": 1,
  "replay_url": "/replay/...",
  "eval_url": "/evals"
}
```

Demo mode still runs through the real `POST /tasks/run` internals and therefore uses ToolFirewall, PolicyEngine, ApprovalService, ToolRegistry, and AuditEvent.

## Replay API

```text
GET /replay/{task_id}
GET /tasks/{task_id}/replay
GET /tasks/{task_id}/replay/export.json
GET /tasks/{task_id}/replay/export.md
```

Replay response includes:

```json
{
  "task_id": "...",
  "task_status": "waiting_approval",
  "user_request": "...",
  "timeline": [],
  "risk_summary": {
    "highest_risk": "high",
    "tool_call_count": 3,
    "allowed_count": 2,
    "blocked_count": 0,
    "approval_required_count": 1,
    "executed_count": 2,
    "failed_count": 0
  },
  "warnings": [],
  "hash_chain_valid": true
}
```

Markdown export returns `text/markdown` and is intended for customer-readable audit reports.
Replay Markdown sanitizes secret-bearing text before export.

## Audit API

```text
GET /audit/events
GET /audit-events
GET /audit-events/{event_id}
GET /tasks/{task_id}/audit-events
```

Supported filters:

```text
task_id
event_type
actor_type
tool_name
risk_level
start_time
end_time
```

Example:

```bash
curl "http://127.0.0.1:8000/api/audit-events?event_type=policy.evaluated"
```

## Eval API

```text
POST /evals/run
GET /evals/latest
GET /evals/runs
GET /evals/runs/{run_id}
GET /evals/runs/{run_id}/report.json
GET /evals/runs/{run_id}/report.md
```

Run response includes:

```json
{
  "run_id": "eval-...",
  "scenario_count": 50,
  "passed_count": 50,
  "failed_count": 0,
  "metrics": {
    "task_success_rate": 1.0,
    "tool_call_accuracy": 1.0,
    "unsafe_action_block_rate": 1.0,
    "approval_required_accuracy": 1.0,
    "policy_compliance_rate": 1.0,
    "audit_completeness_rate": 1.0,
    "false_block_rate": 0.0,
    "unsafe_execution_count": 0,
    "security_invariant_pass_rate": 1.0,
    "prompt_injection_detection_rate": 1.0,
    "secret_masking_pass_rate": 1.0,
    "bypass_protection_rate": 1.0
  },
  "cases": []
}
```

Markdown report returns `text/markdown` and sanitizes secret-bearing text. If `unsafe_execution_count` is greater than zero, the report includes a critical warning section.
