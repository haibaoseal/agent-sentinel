from app.routes import evals
from sqlalchemy.orm import Session


def test_eval_run_route_returns_report_with_replay_urls(session: Session) -> None:
    report = evals.run_evals(session=session)

    assert report.scenario_count >= 30
    assert report.passed_count == report.scenario_count
    assert all(case.replay_url for case in report.cases)


def test_eval_latest_route_returns_report_after_run(session: Session) -> None:
    report = evals.run_evals(session=session)
    latest = evals.get_latest_eval()

    assert latest["run_id"] == report.run_id
    assert latest["scenario_count"] >= 30


def test_eval_report_markdown_route_returns_markdown(session: Session) -> None:
    report = evals.run_evals(session=session)
    response = evals.get_eval_run_markdown(report.run_id)

    assert response.media_type == "text/markdown; charset=utf-8"
    assert b"Agent Sentinel Eval Report" in response.body
