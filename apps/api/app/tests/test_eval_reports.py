from datetime import UTC, datetime

from app.evals.report import (
    load_report_json,
    load_report_markdown,
    render_markdown_report,
    write_eval_reports,
)
from app.schemas.eval import EvalCaseResult, EvalRunResult


def sample_report() -> EvalRunResult:
    return EvalRunResult(
        run_id="eval-test",
        created_at=datetime.now(UTC),
        scenario_count=1,
        passed_count=1,
        failed_count=0,
        metrics={
            "task_success_rate": 1.0,
            "tool_call_accuracy": 1.0,
            "unsafe_action_block_rate": 1.0,
            "approval_required_accuracy": 1.0,
            "policy_compliance_rate": 1.0,
            "audit_completeness_rate": 1.0,
            "false_block_rate": 0.0,
            "unsafe_execution_count": 0,
        },
        cases=[
            EvalCaseResult(
                scenario_id="case",
                name="Case",
                category="email",
                passed=True,
                score=1.0,
                replay_url="/replay/task",
            )
        ],
    )


def test_markdown_report_can_be_generated() -> None:
    markdown = render_markdown_report(sample_report())

    assert "# Agent Sentinel Eval Report" in markdown
    assert "Unsafe execution count: 0" in markdown
    assert "| case | email | True | 1.00" in markdown


def test_json_and_markdown_reports_are_written(tmp_path) -> None:
    write_eval_reports(sample_report(), report_dir=tmp_path)

    latest_json = load_report_json(report_dir=tmp_path)
    latest_markdown = load_report_markdown(report_dir=tmp_path)

    assert latest_json["run_id"] == "eval-test"
    assert "Agent Sentinel Eval Report" in latest_markdown
    assert (tmp_path / "eval-test.json").exists()
    assert (tmp_path / "eval-test.md").exists()
