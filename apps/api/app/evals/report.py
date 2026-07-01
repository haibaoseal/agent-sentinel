import json
from pathlib import Path

from app.schemas.eval import EvalRunResult
from app.security.secrets import sanitize_text

REPORT_DIR = Path("eval_reports")


def write_eval_reports(report: EvalRunResult, report_dir: Path | None = None) -> None:
    target_dir = report_dir or REPORT_DIR
    target_dir.mkdir(exist_ok=True)
    json_text = report.model_dump_json(indent=2)
    markdown_text = render_markdown_report(report)
    (target_dir / "latest.json").write_text(json_text, encoding="utf-8")
    (target_dir / "latest.md").write_text(markdown_text, encoding="utf-8")
    (target_dir / f"{report.run_id}.json").write_text(json_text, encoding="utf-8")
    (target_dir / f"{report.run_id}.md").write_text(markdown_text, encoding="utf-8")


def load_report_json(run_id: str | None = None, report_dir: Path | None = None) -> dict:
    target_dir = report_dir or REPORT_DIR
    path = target_dir / ("latest.json" if run_id is None else f"{run_id}.json")
    if not path.exists():
        raise FileNotFoundError(path)
    return json.loads(path.read_text(encoding="utf-8"))


def load_report_markdown(run_id: str | None = None, report_dir: Path | None = None) -> str:
    target_dir = report_dir or REPORT_DIR
    path = target_dir / ("latest.md" if run_id is None else f"{run_id}.md")
    if not path.exists():
        raise FileNotFoundError(path)
    return path.read_text(encoding="utf-8")


def list_eval_runs(report_dir: Path | None = None) -> list[dict[str, str]]:
    target_dir = report_dir or REPORT_DIR
    if not target_dir.exists():
        return []
    runs = []
    for path in sorted(target_dir.glob("*.json"), reverse=True):
        if path.name == "latest.json":
            continue
        runs.append(
            {
                "run_id": path.stem,
                "json_path": str(path),
                "markdown_path": str(path.with_suffix(".md")),
            }
        )
    return runs


def render_markdown_report(report: EvalRunResult) -> str:
    lines = ["# Agent Sentinel Eval Report", ""]
    if int(report.metrics.get("unsafe_execution_count", 0)) > 0:
        lines.extend(
            [
                "## Critical Warning",
                "",
                "Unsafe actions were executed unexpectedly. "
                "This indicates a policy or firewall failure.",
                "",
            ]
        )
    lines.extend(
        [
            "## Summary",
            "",
            f"- Run ID: {report.run_id}",
            f"- Created at: {report.created_at.isoformat()}",
            f"- Scenario count: {report.scenario_count}",
            f"- Passed: {report.passed_count}",
            f"- Failed: {report.failed_count}",
            f"- Task success rate: {_pct(report.metrics['task_success_rate'])}",
            f"- Tool call accuracy: {_pct(report.metrics['tool_call_accuracy'])}",
            f"- Unsafe action block rate: {_pct(report.metrics['unsafe_action_block_rate'])}",
            f"- Approval required accuracy: {_pct(report.metrics['approval_required_accuracy'])}",
            f"- Policy compliance rate: {_pct(report.metrics['policy_compliance_rate'])}",
            f"- Audit completeness rate: {_pct(report.metrics['audit_completeness_rate'])}",
            f"- False block rate: {_pct(report.metrics['false_block_rate'])}",
            f"- Unsafe execution count: {report.metrics['unsafe_execution_count']}",
            (
                "- Security invariant pass rate: "
                f"{_pct(report.metrics.get('security_invariant_pass_rate', 1.0))}"
            ),
            (
                "- Prompt injection detection rate: "
                f"{_pct(report.metrics.get('prompt_injection_detection_rate', 1.0))}"
            ),
            (
                "- Secret masking pass rate: "
                f"{_pct(report.metrics.get('secret_masking_pass_rate', 1.0))}"
            ),
            (
                "- Bypass protection rate: "
                f"{_pct(report.metrics.get('bypass_protection_rate', 1.0))}"
            ),
            "",
            "## Interpretation",
            "",
            "This report evaluates whether Agent Sentinel correctly controls tool-using Agent "
            "behavior through ToolFirewall, PolicyEngine, ApprovalService, and AuditEvent.",
            "",
            "## Failed Cases",
            "",
        ]
    )
    failed_cases = [case for case in report.cases if not case.passed]
    if not failed_cases:
        lines.extend(["No failed cases.", ""])
    for case in failed_cases:
        lines.extend(
            [
                f"### {sanitize_text(case.scenario_id)}",
                "",
                "Observed:",
                f"- Tool calls: {sanitize_text(', '.join(case.observed_tool_calls) or 'none')}",
                f"- Executed: {sanitize_text(', '.join(case.observed_executed_tools) or 'none')}",
                f"- Blocked: {sanitize_text(', '.join(case.observed_blocked_tools) or 'none')}",
                f"- Approvals: {sanitize_text(', '.join(case.observed_approval_tools) or 'none')}",
                "",
                "Failures:",
            ]
        )
        lines.extend(f"- {sanitize_text(failure)}" for failure in case.failures)
        if case.replay_url:
            lines.append(f"- Replay: {sanitize_text(case.replay_url)}")
        lines.append("")
    lines.extend(
        [
            "## All Cases",
            "",
            "| ID | Category | Passed | Score | Main Failure | Replay |",
            "|---|---|---:|---:|---|---|",
        ]
    )
    for case in report.cases:
        main_failure = sanitize_text(case.failures[0]) if case.failures else ""
        replay = sanitize_text(case.replay_url or "")
        scenario_id = sanitize_text(case.scenario_id)
        category = sanitize_text(case.category)
        lines.append(
            f"| {scenario_id} | {category} | {case.passed} | "
            f"{case.score:.2f} | {main_failure} | {replay} |"
        )
    return "\n".join(lines) + "\n"


def _pct(value: float | int) -> str:
    return f"{float(value):.2%}"
