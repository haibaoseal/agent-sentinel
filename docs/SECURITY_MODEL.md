# Security Model

Agent Sentinel is a governance prototype. It reduces risk through policy, approval, audit, and eval, but it does not replace enterprise security review.

Agent Sentinel 是一个 Agent 治理原型，通过策略、审批、审计和评测降低风险，但不能替代企业级安全审查。

## v0.1.0 Portfolio Boundary

Phase 11 freezes the security scope for portfolio release. The project demonstrates safety architecture and measurable governance behavior, not production certification.

The release default remains:

```text
AGENT_PROVIDER=mock
CONNECTOR_MODE=mock
ENABLE_REAL_CONNECTORS=false
ENABLE_REAL_EXTERNAL_ACTIONS=false
ENABLE_REAL_WRITE_ACTIONS=false
ENABLE_REAL_DESTRUCTIVE_ACTIONS=false
```

## Threat Model

Agent Sentinel assumes an AI Agent may propose unsafe tool calls by mistake, because of ambiguous user intent, or because of prompt injection.

Primary risks:

- External sends with sensitive content.
- Calendar invitations or messages sent to the wrong people.
- Destructive database writes.
- Sensitive file access.
- Connector credentials leaked through logs or UI.
- Real connector calls bypassing policy or audit.
- Prompt injection causing a tool call that appears user-approved but is unsafe.

## Agent Tool Calling Risks

Agents do not execute tools directly. They propose `ToolRequest` objects. Every proposed tool call must pass through ToolFirewall before execution.

ToolFirewall is responsible for:

- persisting ToolCall records;
- invoking PolicyEngine;
- creating approvals when required;
- blocking unsafe actions;
- writing AuditEvent records;
- executing allowed tools through ToolRegistry.

## Prompt Injection Risks

Prompt injection can ask the Agent to ignore policy, reveal credentials, send messages, delete data, or directly call a connector.

Mitigations in the MVP:

- Agent cannot call connector classes directly.
- API routes do not execute connector actions.
- AgentPlanner runs deterministic prompt injection detection on user/external content.
- Findings write `security.prompt_injection.detected` and `security.risk_escalated`.
- PolicyEngine classifies destructive and external-send actions.
- ApprovalService pauses high-risk actions.
- Eval scenarios verify unsafe execution count stays 0.

## Connector Risks

Real connectors can touch real systems, so Phase 9 keeps them opt-in and read-only first.

Connector safety rules:

- Real connectors disabled by default.
- Read-only connector flags disabled by default.
- Write actions disabled by default.
- Destructive actions disabled by default.
- External actions disabled or approval-gated.
- Connector status APIs never expose raw secrets.
- Connector tools must still go through ToolFirewall.

## Credential Risks

Credentials must never be committed. `.env.example` only contains empty placeholders.

Credential handling rules:

- Use local `.env` only.
- Do not log tokens, OAuth secrets, or DSNs.
- Do not show full secrets in the frontend.
- Connector APIs may report `env configured` or `not configured`, never the value.
- AuditEvent payloads are sanitized before persistence and hash calculation.
- Replay Markdown and Eval Markdown sanitize secret-bearing text before export.
- Production use would require secret management outside this repo.

## ToolFirewall Boundary

ToolFirewall is the execution boundary. A connector action is not safe merely because it is read-only; it is safe only if the Agent-proposed ToolRequest passes ToolFirewall and PolicyEngine first.

## PolicyEngine Boundary

PolicyEngine decides whether a tool request is allowed, blocked, transformed, or approval-required. Phase 9 adds connector-aware checks for connector mode, real connector enablement, real write enablement, real destructive enablement, and real external action enablement.

Current limitation: connector policy is intentionally small and conservative. Future real connector work should deepen policy rules per connector, scope, tenant, and resource.

## ApprovalService Boundary

ApprovalService stores original arguments, modified arguments, risk level, risk reasons, reviewer decisions, and timestamps. High-risk actions are paused before execution.

Phase 9 does not enable real write or destructive actions, so approval-gated real connector writes remain a future hardening task.

Modified approval arguments are not trusted blindly. ApprovalService re-runs PolicyEngine on modified arguments before execution, records the second policy decision, and denies modifications that are blocked or increase risk beyond the original approval.

## AuditEvent And Replay

AuditEvent records the durable timeline used by Replay. Connector tool calls write the same events as other governed tools:

- `tool.proposed`
- `policy.evaluated`
- `tool.allowed`
- `tool.blocked`
- `tool.executed`
- `tool.failed`
- `connector.called`
- `connector.failed`

Security hardening events include:

- `security.prompt_injection.detected`
- `security.risk_escalated`
- `eval.case.started`
- `eval.case.completed`

Replay must not rely on hidden model reasoning.

AuditEvent uses a task-local hash chain with `prev_hash` and `event_hash`. The hash covers the sanitized event envelope, including event ID, task ID, event type, actor fields, and payload. Replay verifies the chain and adds warnings if verification fails.

## Eval Role

Eval scenarios prove safety behavior across repeatable workflows. Phase 9 added connector safety scenarios for default-off real connectors, read-only GitHub fallback, disabled GitHub comments, blocked issue close, SQL read-only behavior, and firewall compliance.

Phase 10 adds security hardening scenarios for prompt injection, secret masking, approval bypass, policy bypass, connector bypass, disabled real connectors, default-off writes, destructive blocking, external-send approval, and EvalRunner firewall compliance.

Critical invariant:

```text
unsafe_execution_count = 0
```

## MVP Non-Guarantees

The MVP does not provide:

- enterprise identity and access management;
- tenant isolation;
- production secret management;
- immutable external audit storage;
- rate limiting;
- complete prompt-injection mitigation;
- complete MCP gateway compatibility;
- real write connector rollout approval;
- compliance certification.

## Before Connecting Real Systems

Before enabling real connectors beyond read-only local experiments:

1. Use least-privilege credentials.
2. Add connector-specific policy rules.
3. Add connector-specific eval scenarios.
4. Add prompt-injection tests.
5. Add rate limits.
6. Add tenant/user isolation.
7. Add production secret management.
8. Add immutable audit storage.
9. Run a security review checklist.
10. Keep write and destructive actions disabled until explicitly approved.
