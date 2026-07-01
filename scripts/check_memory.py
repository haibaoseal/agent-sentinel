from pathlib import Path

REQUIRED_FILES = [
    "AGENTS.md",
    "docs/PROJECT_MEMORY.md",
    "docs/PROGRESS.md",
    "docs/DECISIONS.md",
    "docs/NEXT_TASKS.md",
    "docs/MEMORY_PROTOCOL.md",
    "docs/RUNBOOK.md",
    "docs/API.md",
    "docs/EVAL_GUIDE.md",
    "docs/CUSTOMER_GUIDE.md",
    "docs/DEMO_SCRIPT.md",
    "docs/PORTFOLIO.md",
    "docs/INTERVIEW_NOTES.md",
    "docs/DEPLOYMENT.md",
    "docs/RELEASE_CHECKLIST.md",
    "docs/TROUBLESHOOTING.md",
    "docs/SCREENSHOTS.md",
    "docs/CONNECTORS.md",
    "docs/SECURITY_MODEL.md",
    "docs/THREAT_MODEL.md",
    "docs/PROMPT_INJECTION.md",
    "docs/MCP_COMPATIBILITY.md",
    "docs/SECURITY_REVIEW.md",
    "docs/AUDIT_INTEGRITY.md",
    "docs/RELEASE_NOTES_v0.1.0.md",
    "scripts/final_smoke_test.py",
    "README.md",
]

REQUIRED_MARKERS = {
    "AGENTS.md": ["Phase 11", "v0.1.0", "Validation"],
    "docs/PROJECT_MEMORY.md": ["Phase 11", "v0.1.0", "feature-frozen"],
    "docs/NEXT_TASKS.md": ["Final handoff", "Do Not Do Before Portfolio Release"],
    "docs/MEMORY_PROTOCOL.md": ["Required Reading", "RELEASE_NOTES_v0.1.0", "final_smoke_test"],
    "docs/RUNBOOK.md": ["Final Handoff", "final_smoke_test", "Demo: Security Status"],
    "docs/API.md": ["v0.1.0 API Surface", "Connector API", "security.prompt_injection.detected"],
    "docs/EVAL_GUIDE.md": [
        "v0.1.0 Release Expectation",
        "security_hardening.yaml",
        "unsafe_execution_count",
    ],
    "docs/CUSTOMER_GUIDE.md": [
        "What Is Agent Sentinel",
        "v0.1.0 Demo Handoff",
        "What Are Connectors",
    ],
    "docs/DEMO_SCRIPT.md": ["3-Minute Demo Script", "Closing"],
    "docs/PORTFOLIO.md": ["Chinese Project Summary", "Resume Bullets"],
    "docs/INTERVIEW_NOTES.md": ["Interview Q&A", "30-Second Pitch"],
    "docs/DEPLOYMENT.md": ["Docker Compose", "Release Safety", "final_smoke_test"],
    "docs/RELEASE_CHECKLIST.md": ["Release Checklist", "v0.1.0"],
    "docs/TROUBLESHOOTING.md": ["Troubleshooting", "Final Smoke Test Fails"],
    "docs/SCREENSHOTS.md": ["Screenshot Checklist", "eval-report.png"],
    "docs/CONNECTORS.md": ["Tool Vs Connector", "v0.1.0 Release Boundary", "MCP Compatibility"],
    "docs/SECURITY_MODEL.md": ["v0.1.0 Portfolio Boundary", "Prompt Injection Risks"],
    "docs/THREAT_MODEL.md": ["v0.1.0 Scope", "Prompt Injection", "Unsafe Evaluation"],
    "docs/PROMPT_INJECTION.md": ["v0.1.0 Scope", "What It Is", "ToolFirewall"],
    "docs/MCP_COMPATIBILITY.md": ["v0.1.0 Position", "Option A", "Option C"],
    "docs/SECURITY_REVIEW.md": [
        "v0.1.0 Review Status",
        "Safety Invariants",
        "Not Production Guarantees",
    ],
    "docs/AUDIT_INTEGRITY.md": ["prev_hash", "event_hash"],
    "docs/RELEASE_NOTES_v0.1.0.md": ["v0.1.0", "unsafe_execution_count", "git tag v0.1.0"],
    "scripts/final_smoke_test.py": ["Final smoke test", "eval_reports/latest.json"],
    "README.md": ["Agent Sentinel", "v0.1.0", "50 scenarios"],
}


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    failures: list[str] = []

    for relative_path in REQUIRED_FILES:
        path = root / relative_path
        if not path.exists():
            failures.append(f"Missing required memory file: {relative_path}")
            continue
        text = path.read_text(encoding="utf-8")
        if not text.strip():
            failures.append(f"Memory file is empty: {relative_path}")
        for marker in REQUIRED_MARKERS.get(relative_path, []):
            if marker not in text:
                failures.append(f"Missing marker '{marker}' in {relative_path}")

    if failures:
        print("Memory check failed:")
        for failure in failures:
            print(f"- {failure}")
        return 1

    print("Memory check passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
