# ⚠️ Archived — superseded by `sentinel-mcp`

This repository is an **archived prototype**. It is kept for history, not for use.

**The maintained project is [`sentinel-mcp`](../sentinel-mcp)**, which merges this
codebase with the evaluation workbench from `xiangmu2` into a single governed tool
runtime.

## Why it was superseded

An adversarial audit of this code found several defects that the test suite could not
see. They are documented here because they are the reason the rewrite exists, and
because "the tests were green" turned out not to mean what it appeared to:

| Defect found here | What it looked like | How `sentinel-mcp` addresses it |
|---|---|---|
| `ToolFirewall.intercept(request, session=None)` executed tools while skipping **every** audit write and approval record | An ungoverned entry point in a governance runtime | `session` is mandatory; CI greps for the optional-session signature |
| The audit hash chain ordered writes by `(created_at DESC, id DESC)` but replay by `(created_at ASC, id ASC)` | An *honestly written* chain failed verification whenever two events shared a timestamp | Chain order comes from an explicit gap-free `seq`, with a `(task_id, seq)` unique constraint |
| `secret_masking_pass_rate` was a relabelled pass flag; the scenarios carrying that tag asserted nothing about masking | Reporting 100% while measuring nothing | Metrics report their own denominators; a metric with no checks is reported as absent, never as a perfect rate |
| Redaction let through `sk-` in uppercase, `ghp_`, `xoxb-`, Azure-style hex, Chinese national IDs and spaced phone numbers. `Bearer abc+/def==` became `[REDACTED]+/def==`, looking redacted while leaking the tail | A redactor that produced false confidence | Shape-based, case-insensitive matching over 22 formats; tests assert the **absence** of a discriminating substring |
| The test that "verified" redaction probed only the shapes its own regexes already covered | A test that could never discover a gap | Redaction is verified end to end through the persistence path |
| A scenario asserted `delete_calendar_event` was blocked, but no such tool existed | A green cell covering a missing implementation | Every scenario is contract-checked against the registry; an unregistered tool stops the suite |
| The scripted agent mapped question keywords straight to a fixed tool list | A tool loop that was decorative — every call decided before the first result existed | The provider decides from accumulated tool results, so the loop is genuinely iterative |
| Retrieval scored by raw token overlap with no IDF | An unrelated question returned three "citations"; 64% of one query's score came from function characters | BM25 with real IDF, CJK bigram matching, and a relevance floor |
| Citation binding joined all cited excerpts and tested the blob | The inline citation id was decorative — a claim attributed to the wrong chunk passed | Per-id grounding: each sentence's own citations must support it |
| The output guardrail was three literal strings | An answer contradicting its own citation passed | Capability-claim checks with polarity awareness and per-id grounding |

## What is worth keeping from here

Three things survived into the rewrite largely intact, and they were genuinely good:

- The `ToolFirewall` / `PolicyEngine` / `ApprovalService` separation, which is what made
  the MCP gateway possible later.
- The YAML ruleset, including fail-closed defaults for unknown tools and unknown actions.
- The real, falsifiable tests in `test_security_invariants.py` and `test_bypass_protection.py`,
  which assert observable behaviour rather than re-asserting constants.

See `sentinel-mcp/README.md` for the current architecture, and
`sentinel-mcp/scripts/demo_guardrails.py` for a live demonstration of the bypasses
listed above being stopped.
