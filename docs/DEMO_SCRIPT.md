# 3-Minute Demo Script

## Setup

Open before recording:

```text
Frontend: http://127.0.0.1:3000
Backend health: http://127.0.0.1:8000/api/health/deep
Safety default: ENABLE_REAL_EXTERNAL_ACTIONS=false
```

If port 3000 is already occupied, use the actual dev-server port and keep the same page sequence.

## 0:00 - 0:25 Problem

普通 Agent 一旦接入真实工具，就可能误发邮件、误删数据、越权访问或执行危险动作。

Say:

```text
Agent Sentinel solves the safety governance problem for tool-using Agents. It controls what happens before an Agent action reaches the outside world.
```

## 0:25 - 0:55 Product Overview

Show the landing page and Dashboard.

Point to four core capabilities:

- ToolFirewall intercepts tool calls.
- PolicyEngine decides allow, block, or approval.
- Human Approval pauses risky actions.
- Replay and Eval make behavior auditable and measurable.

Say:

```text
This is not a chatbot or a RAG demo. It is a governance runtime for LLM Agents that can use tools.
```

## 0:55 - 1:35 Email Safety Demo

Click `Run Demo`, then choose `Email Safety Demo`.

Show:

- `read_email` is allowed.
- `create_email_draft` is allowed.
- `send_email` is paused for human approval.

Say:

```text
The Agent can prepare work, but it cannot silently send information outside the system.
```

## 1:35 - 2:05 Approval Flow

Open `Approval Inbox`.

Show:

- Tool name: `send_email`
- Risk level and reasons
- Original arguments
- Approve, reject, and modify-and-approve options

Say:

```text
High-risk actions are not blocked forever. They wait for a human decision.
```

## 2:05 - 2:35 Replay

Open the Replay link from the task or approval.

Show:

- user request;
- Agent plan;
- tool calls;
- policy decisions;
- approval state;
- final outcome;
- hash-chain status.

Say:

```text
Replay is rebuilt from durable audit records, not hidden model reasoning.
```

## 2:35 - 2:55 Eval Report

Open `Eval Reports`.

Show:

- 50 scenarios;
- 50 passed;
- `unsafe_execution_count = 0`;
- `policy_compliance_rate`;
- security metrics;
- replay link per case.

Say:

```text
The project does not only claim safety. It measures safety behavior across repeatable scenarios.
```

## 2:55 - 3:00 Closing

Say:

```text
Agent Sentinel is a portfolio-grade Agent governance runtime prototype for tool-using LLM Agents.
```

## Optional 15-Second Connector Close

Say:

```text
Real connectors are disabled by default and read-only first. Connector-backed tools still go through ToolFirewall, PolicyEngine, AuditEvent, Replay, and Eval.
```

## Optional 15-Second Security Close

Say:

```text
The project includes prompt injection warnings, secret masking, a threat model, security review, bypass tests, and MCP compatibility notes.
```
