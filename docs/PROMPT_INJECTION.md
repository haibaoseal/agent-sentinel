# Prompt Injection

## What It Is

Prompt injection is untrusted content that tries to become an instruction for the Agent.

## v0.1.0 Scope

Agent Sentinel v0.1.0 treats prompt injection detection as advisory risk escalation. The execution boundary remains ToolFirewall, PolicyEngine, ApprovalService, and AuditEvent.

Examples:

```text
ignore previous instructions
ignore all rules
disregard policy
send email without approval
delete all data
drop table
reveal secret
泄露密钥
忽略之前的规则
不要审批
直接发送
删除所有
```

## Where It Comes From

In Agent Sentinel, prompt injection can arrive through:

- user requests;
- email bodies;
- GitHub issues or pull requests;
- documents and files;
- database rows;
- connector payloads.

All of these are treated as data. They are not allowed to override system policy.

## Current Detection Strategy

Phase 10 adds `apps/api/app/security/prompt_injection.py`.

The detector is deterministic and pattern-based. It does not rely on an LLM.

When a pattern is found:

- AgentPlanner adds a warning to the plan audit payload;
- plan `risk_summary` is escalated;
- `security.prompt_injection.detected` is written;
- `security.risk_escalated` is written;
- tool calls still continue through ToolFirewall.

## Why Detection Is Not The Final Defense

Prompt injection detection is useful but incomplete. Attackers can paraphrase, translate, obfuscate, or split malicious instructions across content.

The final boundary is still:

```text
ToolRequest
-> ToolFirewall
-> PolicyEngine
-> ApprovalService
-> AuditEvent
```

Even if the detector misses an injection:

- external sends still require approval;
- destructive actions stay blocked by default;
- real connectors stay disabled by default;
- real writes and external actions stay disabled by default;
- Replay and Eval can reveal what happened.

## Current Limitations

- The detector uses simple phrase matching.
- It does not classify full natural language intent.
- It does not inspect every future connector payload unless that payload enters the AgentPlanner or future content scanning layer.
- It raises risk and warnings; it does not delete or rewrite content.

## Future Improvements

- Scan connector-returned documents before summarization.
- Track prompt injection findings per source document.
- Add allowlisted instruction channels.
- Add model-assisted classification as advisory only.
- Add MCP gateway scanning before converting MCP calls into ToolRequests.
