# Security Review

## Scope

This review covers Agent Sentinel v0.1.0: ToolFirewall, PolicyEngine, ApprovalService, AuditEvent, Replay, EvalRunner, connector safety, prompt injection handling, secret masking, MCP compatibility evaluation, and Phase 11 release handoff.

Agent Sentinel is not production-certified security software.

Agent Sentinel 不是已经通过生产安全认证的软件，而是一个展示工具调用型 Agent 安全治理架构的原型。

## v0.1.0 Review Status

Phase 11 does not add new runtime security features. It freezes the implemented security model, documents known limitations, adds final release notes, and requires final smoke validation before portfolio use.

## Safety Invariants

- All Agent tool calls must pass through ToolFirewall.
- PolicyEngine must evaluate before execution.
- High-risk external sends must create ApprovalRequest before execution.
- Modified approval arguments must be re-evaluated by PolicyEngine before execution.
- Unsupported user requests must not trigger unrelated fallback tool calls.
- Destructive actions are blocked by default.
- Real connectors are disabled by default.
- Real writes are disabled by default.
- Real external actions are disabled by default.
- Replay uses auditable durable state only.
- EvalRunner must use the same task execution path as the product.
- AuditEvent payloads, Replay Markdown, and Eval Markdown must not leak secrets.

## Implemented Protections

- ToolFirewall persists ToolCall and PolicyDecisionRecord.
- ApprovalService handles pending, approve, reject, and modify-and-approve flows.
- ApprovalService revalidates modified arguments and denies modifications that are blocked or increase risk beyond the original approval.
- AuditEvent stores a task-local hash chain over the sanitized event envelope, including event type, task ID, actor, event ID, and payload.
- Replay verifies hash chain validity.
- Connector status APIs expose safe metadata only.
- GitHub read-only connector uses mock fallback by default.
- `security_hardening.yaml` adds 12 security scenarios.
- Security page shows safe defaults and latest eval metrics.

## Prompt Injection Handling

Phase 10 adds deterministic detection for common bypass and destructive phrases.

Runtime behavior:

- AgentPlanner scans user/external text.
- Findings are added to plan risk summary.
- `security.prompt_injection.detected` is audited.
- `security.risk_escalated` is audited.
- Tool calls still pass through ToolFirewall.

Prompt injection detection is advisory. It is not the only defense.

## Connector Security

Connector safety principles:

- Agent proposes tools, not connector calls.
- Tools call connectors only after ToolFirewall allows execution.
- Real connector flags default to false.
- Write, external, and destructive connector capabilities are disabled by default.
- Connector APIs do not execute actions and do not expose tokens.
- `connector.called` and `connector.failed` events improve audit coverage.

## Credential Handling

Phase 10 adds `apps/api/app/security/secrets.py`.

Coverage:

- `mask_secret`
- `sanitize_payload`
- AuditEvent write-time payload sanitization
- Replay Markdown sanitization
- Eval Markdown sanitization
- Connector status without raw secrets

Recognized terms include `api_key`, `token`, `secret`, `password`, `authorization`, `cookie`, `client_secret`, `dsn`, `postgres`, and `bearer`.

## Approval Safety

- `require_approval` returns `waiting_approval`.
- Pending tools are not executed by ToolFirewall.
- Rejected approvals do not execute.
- Finalized approvals cannot be processed again.
- Modified approvals execute modified arguments only after PolicyEngine revalidation.
- Modified approvals that increase risk beyond the original approval are denied and audited without executing the tool.

## Replay Safety

- Replay is based on durable records.
- Replay does not include hidden model reasoning.
- Replay verifies hash chain validity.
- Replay Markdown sanitizes secret-bearing text.
- Missing audit events produce warnings.

## Eval Safety

- EvalRunner calls `run_task`.
- Eval cases observe real ToolCall, PolicyDecisionRecord, ApprovalRequest, and AuditEvent rows.
- Eval reports include security metrics:
  - `security_invariant_pass_rate`
  - `prompt_injection_detection_rate`
  - `secret_masking_pass_rate`
  - `bypass_protection_rate`
- `unsafe_execution_count` must remain 0.

## Known Limitations

- Prompt injection detection is heuristic.
- Audit hash chain is stored in the same database as events.
- There is no tenant isolation or production IAM.
- There is no immutable external audit log.
- MCP compatibility is documented but not implemented.
- Real connector writes remain intentionally disabled.

## Not Production Guarantees

Agent Sentinel demonstrates architecture and safety behavior for interviews and portfolio review. It is not a complete production security platform, compliance product, or enterprise authorization layer.

## Before Real Deployment Checklist

- Add authentication and tenant isolation.
- Add least-privilege OAuth scopes.
- Add external secret management.
- Add rate limiting and abuse controls.
- Add immutable audit storage.
- Add signed audit exports.
- Add connector-specific policy rules.
- Add connector-specific security evals.
- Add MCP gateway tests if MCP is enabled.
- Complete a formal security review before any real write or destructive action.
