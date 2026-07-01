# Connectors

## Purpose

Connectors allow Agent Sentinel tools to use mock or opt-in real data sources while preserving governance through ToolFirewall, PolicyEngine, ApprovalService, AuditEvent, Replay, and Eval.

## Tool Vs Connector

Tool is what the Agent proposes.

Connector is the implementation behind a tool.

Correct flow:

```text
Agent
-> ToolRequest
-> ToolFirewall
-> PolicyEngine
-> ToolRegistry
-> Tool
-> Connector
-> AuditEvent
```

Phase 10 adds explicit connector audit coverage:

- `connector.called` when a governed connector tool is allowed and about to execute.
- `connector.failed` when a governed connector execution fails.

Forbidden flow:

```text
Agent -> Connector
API route -> Connector execution
```

Connector status APIs may inspect configuration and health, but they must not execute connector actions.

## Safety Defaults

- Real connectors disabled by default.
- Read-only first.
- Write disabled by default.
- Destructive actions blocked by default.
- External actions disabled or approval-gated.
- Credentials never committed.
- Tokens, secrets, and DSNs are never returned by API.
- AuditEvent payloads are sanitized before storage.
- Mock tools remain the default.

## v0.1.0 Release Boundary

Phase 11 does not expand connector capability. The portfolio release demonstrates connector governance through mock mode, safe status APIs, read-only GitHub interface design, connector audit events, and connector eval scenarios.

Real writes, destructive actions, and real external actions remain disabled before portfolio release.

## Connector Modes

- `mock`: default local demo mode.
- `real_readonly`: opt-in real read access for selected connectors.
- `real_write_approval_gated`: reserved future mode for explicit write actions behind approval.
- `real_destructive_blocked`: destructive actions stay blocked unless a future security review changes the contract.

## Environment Flags

```text
CONNECTOR_MODE=mock
ENABLE_REAL_CONNECTORS=false
ENABLE_REAL_EXTERNAL_ACTIONS=false
ENABLE_REAL_WRITE_ACTIONS=false
ENABLE_REAL_DESTRUCTIVE_ACTIONS=false
ENABLE_GITHUB_READONLY=false
GITHUB_TOKEN=
POSTGRES_READONLY_DSN=
```

All real connector flags are opt-in and belong in local `.env`, never in committed files with real values.

## Current Connectors

- Mock Email: active through existing mock tools.
- Mock Calendar: active through existing mock tools.
- Mock SQL: active through existing mock tools.
- Mock File: active through existing mock tools.
- Mock GitHub: active through existing mock tools.
- GitHub Read-Only: implemented as a connector interface with mock fallback.
- PostgreSQL Read-Only: not implemented yet; existing SQL safety scenarios cover read-only SELECT and destructive SQL blocking.

## GitHub Read-Only Status

Supported governed tools:

- `github_list_issues`
- `github_read_issue`
- `github_list_pull_requests`
- `github_read_pull_request`

Disabled tools:

- `github_post_issue_comment`
- `github_close_issue`

When `CONNECTOR_MODE=mock`, GitHub read-only tools return mock fallback data. When `CONNECTOR_MODE=real_readonly`, `ENABLE_REAL_CONNECTORS=true`, and `ENABLE_GITHUB_READONLY=true`, the connector may use `GITHUB_TOKEN` for read-only GitHub API calls. If no token is configured, health is degraded and mock fallback remains available.

## Enabling GitHub Read-Only Locally

Use local `.env` only:

```text
CONNECTOR_MODE=real_readonly
ENABLE_REAL_CONNECTORS=true
ENABLE_GITHUB_READONLY=true
GITHUB_TOKEN=...
```

Do not enable:

```text
ENABLE_REAL_WRITE_ACTIONS=true
ENABLE_REAL_DESTRUCTIVE_ACTIONS=true
ENABLE_REAL_EXTERNAL_ACTIONS=true
```

## Connector APIs

```text
GET /api/connectors
GET /api/connectors/health
GET /api/connectors/{connector_name}
GET /api/connectors/{connector_name}/capabilities
```

These APIs expose status, capabilities, and health only. They do not expose raw credentials and do not execute connector actions.

## Adding A New Connector

1. Implement `BaseConnector`.
2. Register it in `ConnectorRegistry`.
3. Expose capabilities.
4. Add governed tools that call the connector through `ToolRegistry`.
5. Add policy rules.
6. Add tests.
7. Add eval scenarios.
8. Update docs.

Agent must never call a connector directly.

## MCP Compatibility

MCP does not change the connector boundary. If future MCP tools are added, MCP calls must become Sentinel `ToolRequest` objects and pass through ToolFirewall, PolicyEngine, ApprovalService, AuditEvent, Replay, and Eval.

See `docs/MCP_COMPATIBILITY.md`.
