# Portfolio Notes

## Chinese Project Summary

Agent Sentinel 是一个面向工具调用型大模型 Agent 的安全运行时与治理平台。系统通过统一 ToolFirewall 拦截 Agent 工具调用，使用 YAML 驱动的 PolicyEngine 进行风险判断，对高风险动作进入人工审批，对危险动作默认阻断，并通过 AuditEvent 重建任务回放时间线，结合 Eval Runner 对 50 个安全、连接器和安全加固场景进行自动评测。项目还设计了真实连接器的只读优先架构，并补充了 prompt injection、secret masking、connector 越权、policy bypass 等安全加固内容。

## English Project Summary

Agent Sentinel is a governance runtime for tool-using LLM Agents. It intercepts Agent tool calls through a unified ToolFirewall, evaluates risk with a YAML-based PolicyEngine, pauses high-risk actions for human approval, records auditable events, reconstructs replay timelines, and evaluates safety behavior across 50 scenarios. The project also includes a read-only-first connector architecture and security hardening for prompt injection, secret masking, connector overreach, and policy bypass risks.

## Resume Bullets

- Built Agent Sentinel, a governance runtime for tool-using LLM Agents, with ToolFirewall, PolicyEngine, human approval, audit replay, and safety evaluation.
- Designed a unified ToolFirewall to intercept Agent tool calls across email, calendar, SQL, file, and connector-backed tools before execution.
- Implemented a YAML-based PolicyEngine and approval workflow to block destructive actions and pause high-risk external actions for human review.
- Developed AuditEvent-based Replay and an Eval Runner with 50 scenarios to measure policy compliance, approval accuracy, audit completeness, and unsafe execution count.
- Hardened approval and audit integrity by revalidating modified approval arguments and hashing complete sanitized audit event envelopes.
- Designed a read-only-first real connector architecture with secure defaults for GitHub/database-style integrations and connector status APIs that avoid secret exposure.
- Added prompt injection warnings, secret masking, bypass-protection tests, a threat model, security review, and MCP compatibility evaluation.

## Technical Stack

- Backend: FastAPI, Pydantic v2, SQLAlchemy 2.x, SQLite.
- Frontend: Next.js, React, TypeScript, Tailwind CSS, lucide-react.
- Safety runtime: ToolFirewall, YAML PolicyEngine, ApprovalService, ToolRegistry.
- Audit and eval: AuditEvent hash chain, Replay service, YAML scenario runner, Markdown/JSON eval reports.
- Packaging: Docker Compose, API Dockerfile, web Dockerfile, `.env.example`, Makefile targets.
- Testing: pytest, ruff, Next.js production build.

## Project Highlights

- Not a chatbot: the project governs actions before execution.
- Not ordinary RAG: the focus is tool-use safety, approval, auditability, and evaluation.
- AgentOps / Agent Governance: demonstrates infrastructure around Agents, not only model prompts.
- Safety by default: mock tools, disabled real connectors, disabled real writes, disabled destructive actions.
- Measurable safety: eval reports track `unsafe_execution_count`, policy compliance, approval accuracy, and security-hardening metrics.
- Interview-ready: includes demo script, release checklist, threat model, security review, and Q&A notes.

## Product Flow

```text
User Request
-> MockAgent
-> ToolRequest
-> ToolFirewall
-> PolicyEngine
-> ApprovalService / ToolRegistry
-> AuditEvent
-> Replay
-> Eval Report
```

## Demo Assets

- Landing page and Dashboard for the product overview.
- Email Safety Demo for human approval.
- Replay page for audit timeline explanation.
- Eval Reports page for measurable safety.
- Connector Settings for default-off real connector safety.
- Security page for threat model and hardening summary.

See `docs/SCREENSHOTS.md` for the screenshot capture checklist.

## Short GitHub Description

Agent Sentinel is a portfolio-grade Agent governance runtime prototype for tool-using LLM Agents. It demonstrates ToolFirewall interception, YAML policy evaluation, human approval, audit replay, scenario-based safety evals, connector safety architecture, and security hardening.

## Known Limitations

- It is a governance prototype, not production-certified security software.
- Real connector writes and destructive actions are intentionally disabled.
- Production deployment would need OAuth hardening, RBAC, tenant isolation, immutable audit storage, monitoring, and alerting.
