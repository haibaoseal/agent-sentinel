# MCP Compatibility

## Relationship Between Agent Sentinel And MCP

MCP exposes tools, resources, and prompts through a standard protocol.

Agent Sentinel governs tool execution.

They fit together when MCP tool calls are treated as proposed actions that still pass through Sentinel governance.

Correct combined flow:

```text
MCP tool call
-> Sentinel MCP Gateway
-> ToolRequest
-> ToolFirewall
-> PolicyEngine
-> allow / block / approval
-> ToolExecutor
-> AuditEvent
-> Replay / Eval
```

MCP must not become a side channel around ToolFirewall.

## Option A: Sentinel Wraps MCP Tools As Internal Tools

Agent Sentinel imports or registers MCP tools as ToolRegistry entries.

Pros:

- Smallest implementation change.
- Existing ToolFirewall, PolicyEngine, ApprovalService, Replay, and Eval continue to work.
- Good for local prototypes and single-tenant demos.

Cons:

- Sentinel must map MCP schemas into internal tool metadata.
- Connector capability boundaries can become unclear if tools are imported in bulk.
- Each MCP server needs an adapter.

## Option B: Sentinel Exposes Governed Tools Through MCP

Agent Sentinel becomes an MCP server that exposes already-governed tools.

Pros:

- External MCP clients can discover Sentinel-governed tools.
- Policy remains internal to Sentinel.
- Useful for demos where a different Agent client wants governed tools.

Cons:

- External clients may expect immediate tool results, but approvals create pending states.
- Requires careful response design for `waiting_approval`.
- Does not protect arbitrary third-party MCP tools unless they are registered through Sentinel.

## Option C: Sentinel Acts As MCP Gateway / Proxy

Agent Sentinel sits between MCP clients and MCP servers.

Pros:

- Strongest security fit.
- Every MCP call can be converted to ToolRequest and evaluated.
- Gateway can enforce prompt injection scanning, secret masking, approval, audit, replay, and eval.
- Works with multiple MCP servers without giving the Agent direct execution authority.

Cons:

- More complex protocol work.
- Needs schema mapping, identity propagation, streaming behavior, and pending approval semantics.
- Needs connector-specific policy and eval coverage.

## Recommendation

Agent Sentinel v0.1.0 should not implement a full MCP server.

Recommended future path:

```text
Post-v0.1.0: design SentinelMCPGateway / MCP wrapper.
```

Option C is the best long-term security architecture. Option A can be used for a small proof of concept if a single MCP tool is wrapped as an internal governed tool.

## v0.1.0 Position

Phase 11 final handoff documents MCP compatibility but keeps implementation out of scope. This avoids adding a second tool protocol before screenshots, demo recording, and internship applications.

## Security Requirements For MCP

Every MCP tool call must still use:

- ToolFirewall;
- PolicyEngine;
- ApprovalService;
- AuditEvent;
- Replay;
- Eval.

Additional MCP-specific requirements:

- MCP server names and tool names must be recorded in AuditEvent payloads.
- MCP tool schemas must declare action type, resource type, risk, and approval requirements.
- MCP resources must be treated as untrusted content.
- Prompt injection warnings must not grant execution authority.
- Secrets from MCP responses must be sanitized before logs, Replay, and Eval reports.
- Approval pending states must be represented explicitly to MCP clients.

## Future Interface Sketch

```python
class SentinelMCPGateway:
    def call_tool(self, server_name: str, tool_name: str, arguments: dict) -> dict:
        request = ToolRequest(
            tool_name=f"mcp.{server_name}.{tool_name}",
            action_type=classify_action(tool_name, arguments),
            resource_type="mcp_tool",
            arguments=arguments,
            requested_by="mcp-client",
        )
        result = ToolFirewall().intercept(request, session=session)
        return serialize_mcp_result(result)
```

The key rule is simple: MCP changes the transport and tool discovery model, not the governance boundary.
