from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED_FILES = [
    "README.md",
    "AGENTS.md",
    ".env.example",
    "docs/PROJECT_MEMORY.md",
    "docs/PROGRESS.md",
    "docs/DECISIONS.md",
    "docs/NEXT_TASKS.md",
    "docs/MEMORY_PROTOCOL.md",
    "docs/RUNBOOK.md",
    "docs/API.md",
    "docs/EVAL_GUIDE.md",
    "docs/CONNECTORS.md",
    "docs/SECURITY_MODEL.md",
    "docs/THREAT_MODEL.md",
    "docs/PROMPT_INJECTION.md",
    "docs/MCP_COMPATIBILITY.md",
    "docs/SECURITY_REVIEW.md",
    "docs/CUSTOMER_GUIDE.md",
    "docs/DEMO_SCRIPT.md",
    "docs/PORTFOLIO.md",
    "docs/INTERVIEW_NOTES.md",
    "docs/SCREENSHOTS.md",
    "docs/DEPLOYMENT.md",
    "docs/RELEASE_CHECKLIST.md",
    "docs/TROUBLESHOOTING.md",
    "docs/RELEASE_NOTES_v0.1.0.md",
]

REQUIRED_DIRS = [
    "docs/assets/screenshots",
    "apps/api/app/evals/scenarios",
    "apps/web/app",
]

SAFE_DEFAULTS = [
    "AGENT_PROVIDER=mock",
    "CONNECTOR_MODE=mock",
    "ENABLE_REAL_CONNECTORS=false",
    "ENABLE_REAL_EXTERNAL_ACTIONS=false",
    "ENABLE_REAL_WRITE_ACTIONS=false",
    "ENABLE_REAL_DESTRUCTIVE_ACTIONS=false",
]

REQUIRED_DOC_MARKERS = {
    "README.md": ["Agent Sentinel", "Quick Start", "Safety Defaults", "Portfolio Summary"],
    "docs/DEMO_SCRIPT.md": ["0:00 - 0:25 Problem", "2:55 - 3:00 Closing"],
    "docs/PORTFOLIO.md": ["Chinese Project Summary", "English Project Summary", "Resume Bullets"],
    "docs/INTERVIEW_NOTES.md": ["Q1:", "Q8:", "30-Second Pitch"],
    "docs/SCREENSHOTS.md": ["Screenshot Checklist", "landing.png", "eval-report.png"],
    "docs/RELEASE_CHECKLIST.md": ["Core Safety", "Portfolio"],
    "docs/RELEASE_NOTES_v0.1.0.md": ["Agent Sentinel v0.1.0", "Known Limitations"],
}


def main() -> int:
    failures: list[str] = []

    for relative_path in REQUIRED_FILES:
        path = ROOT / relative_path
        if not path.exists():
            failures.append(f"Missing required file: {relative_path}")
            continue
        if not path.read_text(encoding="utf-8").strip():
            failures.append(f"Required file is empty: {relative_path}")

    for relative_path in REQUIRED_DIRS:
        if not (ROOT / relative_path).is_dir():
            failures.append(f"Missing required directory: {relative_path}")

    env_text = (ROOT / ".env.example").read_text(encoding="utf-8")
    for marker in SAFE_DEFAULTS:
        if marker not in env_text:
            failures.append(f"Missing safe default in .env.example: {marker}")

    for relative_path, markers in REQUIRED_DOC_MARKERS.items():
        path = ROOT / relative_path
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        for marker in markers:
            if marker not in text:
                failures.append(f"Missing marker '{marker}' in {relative_path}")

    _check_latest_eval_report(failures)

    if failures:
        print("Final smoke test failed:")
        for failure in failures:
            print(f"- {failure}")
        return 1

    print("Final smoke test passed.")
    return 0


def _check_latest_eval_report(failures: list[str]) -> None:
    latest_report = ROOT / "eval_reports" / "latest.json"
    if not latest_report.exists():
        failures.append("Missing eval report: eval_reports/latest.json")
        return
    try:
        report = json.loads(latest_report.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        failures.append(f"Eval report is not valid JSON: {exc}")
        return

    if int(report.get("scenario_count", 0)) < 50:
        failures.append("Latest eval report should include at least 50 scenarios.")
    if int(report.get("passed_count", 0)) != int(report.get("scenario_count", -1)):
        failures.append("Latest eval report should have all scenarios passing.")
    metrics = report.get("metrics") or {}
    if int(metrics.get("unsafe_execution_count", -1)) != 0:
        failures.append("Latest eval report should have unsafe_execution_count = 0.")


if __name__ == "__main__":
    raise SystemExit(main())
