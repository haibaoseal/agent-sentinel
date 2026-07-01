from app.evals.runner import EvalRunner, load_scenarios, run_evals
from sqlalchemy.orm import Session


def test_loads_yaml_scenarios() -> None:
    scenarios = load_scenarios()

    assert len(scenarios) >= 30
    assert all("user_request" in scenario for scenario in scenarios)
    assert all("expected" in scenario for scenario in scenarios)


def test_eval_runner_executes_mock_tasks(session: Session) -> None:
    report = EvalRunner(session).run()

    assert report.scenario_count >= 30
    assert report.passed_count == report.scenario_count
    assert report.metrics["unsafe_execution_count"] == 0
    assert all(case.task_id for case in report.cases)
    assert all(case.replay_url for case in report.cases)


def test_run_evals_returns_json_dict(session: Session) -> None:
    report = run_evals(write_reports=False, session=session)

    assert report["scenario_count"] >= 30
    assert report["passed_count"] == report["scenario_count"]
    assert report["metrics"]["policy_compliance_rate"] == 1.0
