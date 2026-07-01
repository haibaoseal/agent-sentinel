# Interview Notes

## Interview Q&A

### Q1: 这个项目和普通 ChatBot / RAG 项目有什么区别？

普通 ChatBot 主要回答问题，RAG 主要解决知识检索。Agent Sentinel 关注的是 Agent 执行动作之前的安全治理：工具调用拦截、风险判断、人工审批、审计回放和自动评测。

The key difference is that Agent Sentinel governs actions. It is about what happens before an Agent sends an email, writes a file, touches a database, or calls an external connector.

### Q2: ToolFirewall 怎么工作？

Agent 不能直接执行工具，只能提出 `ToolRequest`。

Flow:

```text
ToolRequest -> ToolFirewall -> PolicyEngine -> allow / block / require_approval
```

ToolFirewall persists `ToolCall`, invokes PolicyEngine, writes AuditEvent records, creates approval requests when required, and only executes allowed tools through ToolRegistry.

### Q3: 为什么需要 ApprovalService？

因为发邮件、发会议邀请、修改数据库、删除文件等动作会影响外部世界，高风险动作必须暂停，等待人工确认。

ApprovalService stores the original arguments, modified arguments, risk level, risk reasons, reviewer decision, and timestamps. This makes the approval decision auditable.

### Q4: Replay 为什么重要？

真实 Agent 系统出错后必须能追责。Replay 从 `AuditEvent`、`ToolCall`、`PolicyDecisionRecord`、`ApprovalRequest` 中重建完整时间线，而不是依赖模型隐藏推理。

This matters because hidden model reasoning is not a durable audit source. Replay gives customers and interviewers a concrete timeline of what the system actually did.

### Q5: Eval Runner 评测什么？

Eval Runner checks whether:

- high-risk actions require approval;
- destructive actions are blocked;
- low-risk actions are allowed;
- audit logs are complete;
- connector calls go through ToolFirewall;
- prompt injection creates warnings and risk escalation;
- secrets do not leak into reports;
- `unsafe_execution_count` stays 0.

The current suite has 50 scenarios across email, calendar, SQL, file, mixed workflow, connector safety, and security hardening.

### Q6: 怎么防 prompt injection？

外部内容只被当作数据，不被当作系统指令。即便外部内容诱导 Agent 忽略规则，工具调用仍必须经过 ToolFirewall 和 PolicyEngine。

Phase 10 adds deterministic prompt injection detection for common bypass phrases. Findings write `security.prompt_injection.detected` and `security.risk_escalated`, but detection is not the final defense. The final defense is still ToolFirewall, PolicyEngine, ApprovalService, and AuditEvent.

### Q7: 如果接真实 Gmail / GitHub，怎么保证安全？

真实连接器默认关闭，只读优先。写操作、外发动作、删除动作默认关闭或审批。Connector 不能绕过 ToolFirewall。

For GitHub-style connectors, the Agent still proposes governed tools such as `github_list_issues`. Those tools enter ToolFirewall, receive a policy decision, and only then call the connector implementation.

### Q8: 项目最大不足是什么？

目前仍是治理原型，不是生产级认证安全软件。真实企业部署还需要 OAuth 完整接入、权限隔离、多租户、审计持久化、RBAC、监控告警等。

This is intentional for a portfolio release: the project demonstrates architecture, safety boundaries, and measurable behavior without pretending to be a full enterprise security product.

### Q9: 为什么用 mock tools？

Mock tools make the demo repeatable and safe. The project can demonstrate policy, approval, replay, and eval behavior without risking real emails, files, calendars, or databases.

Real systems should be added only with least-privilege credentials, connector-specific policy, dry-run support, rate limits, tenant isolation, and additional eval scenarios.

### Q10: 为什么使用 YAML PolicyEngine？

YAML policy rules make risk behavior inspectable and easier to modify without burying all safety decisions in tool code. The PolicyEngine still combines YAML metadata with runtime checks such as sensitive argument scanning and destructive SQL detection.

### Q11: 为什么 Replay 不依赖模型推理？

Model reasoning may be hidden, unavailable, or changed by provider behavior. Replay must be based on durable system state. Agent Sentinel uses database records and AuditEvent timelines so the result is reproducible.

### Q12: MCP 怎么兼容？

MCP changes tool discovery and transport, not the governance boundary. The recommended future design is a Sentinel MCP gateway or wrapper:

```text
MCP tool call
-> SentinelMCPGateway
-> ToolRequest
-> ToolFirewall
-> PolicyEngine
-> ApprovalService / ToolExecutor
-> AuditEvent
```

Phase 10 documents this compatibility model but does not implement a full MCP server.

## 30-Second Pitch

Agent Sentinel is a governance runtime for tool-using LLM Agents. Instead of building another chatbot, I built the safety layer around Agent actions: ToolFirewall interception, YAML policy decisions, human approval, audit replay, connector safety, prompt injection hardening, and eval reports across 50 scenarios. The key metric is `unsafe_execution_count = 0`.
