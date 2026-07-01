# Memory Protocol

## Required Reading

Before coding, read:

1. `AGENTS.md`
2. `docs/PROJECT_MEMORY.md`
3. `docs/PROGRESS.md`
4. `docs/DECISIONS.md`
5. `docs/NEXT_TASKS.md`
6. `docs/MEMORY_PROTOCOL.md`
7. `docs/RUNBOOK.md`
8. `docs/API.md`
9. `docs/EVAL_GUIDE.md`
10. `docs/CUSTOMER_GUIDE.md`
11. `docs/DEMO_SCRIPT.md`
12. `docs/PORTFOLIO.md`
13. `docs/INTERVIEW_NOTES.md`
14. `docs/DEPLOYMENT.md`
15. `docs/RELEASE_CHECKLIST.md`
16. `docs/TROUBLESHOOTING.md`
17. `docs/SCREENSHOTS.md`
18. `docs/CONNECTORS.md`
19. `docs/SECURITY_MODEL.md`
20. `docs/THREAT_MODEL.md`
21. `docs/PROMPT_INJECTION.md`
22. `docs/MCP_COMPATIBILITY.md`
23. `docs/SECURITY_REVIEW.md`
24. `docs/AUDIT_INTEGRITY.md`
25. `docs/RELEASE_NOTES_v0.1.0.md`

## Required Updates

Every completed phase must update:

- `docs/PROJECT_MEMORY.md`
- `docs/PROGRESS.md`
- `docs/DECISIONS.md`
- `docs/NEXT_TASKS.md`
- `docs/RUNBOOK.md`
- `docs/API.md`
- `docs/CUSTOMER_GUIDE.md`
- `docs/DEMO_SCRIPT.md`
- `docs/PORTFOLIO.md`
- `docs/INTERVIEW_NOTES.md`
- `docs/DEPLOYMENT.md`
- `docs/RELEASE_CHECKLIST.md`
- `docs/TROUBLESHOOTING.md`
- `docs/SCREENSHOTS.md`
- `docs/CONNECTORS.md`
- `docs/SECURITY_MODEL.md`
- `docs/THREAT_MODEL.md`
- `docs/PROMPT_INJECTION.md`
- `docs/MCP_COMPATIBILITY.md`
- `docs/SECURITY_REVIEW.md`
- `docs/AUDIT_INTEGRITY.md`
- `docs/RELEASE_NOTES_v0.1.0.md`
- `README.md`

Phase 11 and later final handoff work must also keep `scripts/final_smoke_test.py` aligned with release documentation.

## Memory Check

Run:

```bash
python scripts/check_project_memory.py
python scripts/final_smoke_test.py
```

The check verifies that required memory files exist and include the current phase markers.

The final smoke test verifies the v0.1.0 handoff files, safe `.env.example` defaults, eval report status, and required portfolio documentation markers.
