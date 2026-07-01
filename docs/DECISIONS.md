# Decisions

## 2026-07-02

### Use FastAPI

FastAPI gives typed request/response contracts, OpenAPI documentation, and a clean service boundary for Agent/tool governance.

### Default to SQLite

SQLite keeps the demo easy to run locally while SQLAlchemy leaves room for PostgreSQL later.

### Use Mock Connectors in MVP

Mock tools demonstrate governance without risking real emails, calendars, databases, files, or GitHub actions.

### Keep Agent Runtime Pluggable

Agent logic should not be coupled to policy enforcement. Tool requests enter the same firewall whether they come from a mock planner, OpenAI adapter, LangGraph adapter, or another runtime.

### High-Risk Actions Require Approval

External sends and impactful writes are too risky to execute automatically in the MVP, so the policy defaults to approval or blocking.

### Keep Phase 0-3 Eval Lightweight

The early eval runner focuses on policy compliance for individual tool requests. Full Agent workflow evaluation is deferred until the Agent runtime and UI flows exist.

### Provide Direct Commands Alongside Makefile

The project still includes a Makefile for standard developer workflows, but Windows environments may not have `make` installed by default. The README lists direct equivalent commands so the project remains easy to validate.

## Decision: High-risk actions require approval before execution

Reason:
Agent Sentinel 的核心价值不是替 Agent 执行动作，而是在真实执行前提供安全治理层。任何 external_send、destructive、database_write 类型动作默认不能直接执行。

## Decision: Approval stores risk context

Reason:
Approval Inbox should not need to re-run PolicyEngine just to render a card. Storing `risk_level`, `risk_reasons_json`, original arguments, and modified arguments keeps the approval record auditable and stable.

## Decision: Phase 4 uses a deterministic MockAgent

Reason:
The goal of Phase 4 is proving the human-in-the-loop safety loop, not autonomous reasoning quality. A deterministic MockAgent makes demos and tests repeatable.

## Decision: Replay is reconstructed only from auditable state

Reason:
Agent Sentinel must not rely on hidden model reasoning or temporary runtime memory for auditability. Replay must be rebuilt from durable records such as AuditEvent, ToolCall, PolicyDecision, and ApprovalRequest.

Implication:
Every important runtime transition must write an AuditEvent.

## Decision: Markdown export is customer-readable

Reason:
Replay must be useful to customers, interviewers, and auditors, not only developers. Markdown reports summarize risk, policy decisions, approval outcomes, and tool execution without exposing hidden chain-of-thought.

## Decision: Safety must be measured, not only claimed

Reason:
Agent Sentinel should prove that the runtime blocks, approves, audits, and replays Agent actions under repeatable scenarios. Phase 6 evals therefore execute full mock task runs through ToolFirewall, PolicyEngine, ApprovalService, ToolRegistry, and AuditEvent instead of testing isolated policy rules only.

Implication:
Every future safety claim should have at least one structured eval scenario and a report metric that can fail in CI or during a demo.

## Decision: Customer-facing demo mode is required

Reason:
Agent Sentinel's value is easiest to understand through an end-to-end demo. A customer or interviewer should not need to manually create data or understand internal APIs to see the core safety loop.

Implication:
Demo data, demo tasks, replay, approvals, and eval reports must be accessible from a product-friendly UI. Demo mode must still use ToolFirewall, PolicyEngine, ApprovalService, ToolRegistry, and AuditEvent, and must not forge safety results.

## Decision: Release packaging defaults to mock-only safety

Reason:
Phase 8 is meant to make Agent Sentinel easy to run from a clean checkout without increasing risk. Docker, `.env.example`, health checks, and Makefile targets must therefore keep `AGENT_PROVIDER=mock` and `ENABLE_REAL_EXTERNAL_ACTIONS=false` as the default.

Implication:
Any future real connector work must be opt-in, documented, approval-gated, and covered by new eval scenarios before it can be considered release-ready.

## Decision: Real connectors are opt-in and read-only first

Reason:
Agent Sentinel's product value depends on safe governance of tool-using Agents. Real external systems increase risk, so the first connector milestone must prioritize read-only access, explicit enablement, and full auditability.

Implication:
All real connector write, external send, and destructive capabilities remain disabled by default and must be approval-gated or blocked.

## Decision: Security hardening is required before final release

Reason:
Agent Sentinel is a governance platform for tool-using Agents. Its value depends not only on features, but on clearly documented safety boundaries, threat models, bypass resistance, and measurable security behavior.

Implication:
Prompt injection, secret leakage, connector overreach, policy bypass, approval bypass, and audit integrity must be treated as first-class project concerns.

## Decision: MCP must enter through the governance boundary

Reason:
MCP can standardize tools, resources, and prompts, but it can also become a bypass path if the Agent calls MCP tools directly.

Implication:
Future MCP compatibility should prioritize a gateway or wrapper that converts MCP tool calls into Sentinel `ToolRequest` objects before ToolFirewall, PolicyEngine, ApprovalService, AuditEvent, Replay, and Eval.

## Decision: Agent Sentinel v0.1.0 is feature-frozen for portfolio release

Reason:
The core product loop is complete: Agent task execution, ToolFirewall, PolicyEngine, human approval, audit hash chain, Replay, Eval, connector safety, prompt-injection hardening, packaging, and portfolio handoff are implemented. Adding new features before applications would increase risk without improving the main internship signal.

Implication:
Before portfolio release, only bug fixes, documentation polish, screenshots, demo recording, and release packaging should be done. Real writes, destructive actions, full MCP gateway work, authentication, multi-tenant production hardening, and new connector families are post-v0.1.0 work.
