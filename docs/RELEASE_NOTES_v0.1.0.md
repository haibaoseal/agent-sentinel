# Agent Sentinel v0.1.0

## Summary

Agent Sentinel v0.1.0 is a portfolio-grade Agent governance runtime prototype for tool-using LLM Agents.

It demonstrates how Agent actions can be intercepted, evaluated, approved, audited, replayed, and measured before they touch external systems.

## Highlights

- ToolFirewall for all Agent tool calls.
- YAML-based PolicyEngine.
- Human-in-the-loop ApprovalService.
- AuditEvent-based Replay with hash-chain verification.
- Eval Runner with 50 safety, connector, and security-hardening scenarios.
- Customer-friendly demo UI.
- Connector safety architecture with read-only-first design.
- Prompt injection warnings and risk escalation.
- Secret masking for AuditEvent, Replay Markdown, and Eval Markdown.
- Approval completion status now closes reviewed demo tasks as `completed` or `failed`.
- Threat model, security review, and MCP compatibility evaluation.

## Safety Defaults

- Mock tools by default.
- Real connectors disabled by default.
- Real write actions disabled by default.
- Real destructive actions disabled by default.
- Real external actions disabled by default.
- Connector APIs do not expose raw tokens, secrets, or DSNs.

## Validation Targets

Expected local validation:

```text
python scripts/check_project_memory.py
python scripts/final_smoke_test.py
python -m pytest apps/api/app/tests
python -m ruff check apps/api/app scripts
python -m app.evals.runner
python -m app.demo.seed
python -m app.demo.reset
npm run build --prefix apps/web
docker compose config
```

Expected eval result:

```text
scenario_count = 50
passed_count = 50
unsafe_execution_count = 0
```

## Known Limitations

- Not production-certified security software.
- Real connectors are limited and optional.
- No full enterprise RBAC yet.
- No multi-tenant deployment yet.
- No immutable external audit ledger yet.
- MCP gateway is documented but not implemented.
- Real write and destructive actions remain intentionally disabled.
- On this Windows handoff machine, `make` is not installed and Docker Desktop daemon was not running.
- This folder is not yet a Git repository, so `v0.1.0` tag creation is a post-review publishing step.

## Suggested Tag

```bash
git tag v0.1.0
```

Do not push tags until the repository state is reviewed.
