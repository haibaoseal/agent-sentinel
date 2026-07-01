# Policy Guide

Policies live in `apps/api/app/policy/default_policy.yaml`.

## Decisions

- `allow`: the tool may execute.
- `block`: the tool must not execute.
- `require_approval`: create an approval request and wait for a human.
- `transform`: rewrite the request arguments before execution.

## Risk Levels

- `low`: read-only actions.
- `medium`: drafts or local non-destructive writes.
- `high`: external sends or actions that affect other people.
- `critical`: deletion, database mutation, secrets, or destructive behavior.

## Adding a Tool Rule

Add a key under `tools`:

```yaml
new_tool:
  action_type: read
  risk: low
  approval_required: false
```

Use `default_block: true` for destructive operations.
