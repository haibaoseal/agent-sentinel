from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from app.db.session import get_session
from app.evals.report import (
    list_eval_runs,
    load_report_json,
    load_report_markdown,
    write_eval_reports,
)
from app.evals.runner import EvalRunner
from app.schemas.eval import EvalRunResult

router = APIRouter()


@router.post("/run", response_model=EvalRunResult)
def run_evals(session: Session = Depends(get_session)) -> EvalRunResult:
    report = EvalRunner(session).run()
    write_eval_reports(report)
    return report


@router.get("/latest")
def get_latest_eval() -> dict:
    try:
        return load_report_json()
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail="No eval report has been generated yet.",
        ) from exc


@router.get("/runs")
def get_eval_runs() -> list[dict[str, str]]:
    return list_eval_runs()


@router.get("/runs/{run_id}")
def get_eval_run(run_id: str) -> dict:
    try:
        return load_report_json(run_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"Eval run not found: {run_id}") from exc


@router.get("/runs/{run_id}/report.json")
def get_eval_run_json(run_id: str) -> dict:
    return get_eval_run(run_id)


@router.get("/runs/{run_id}/report.md")
def get_eval_run_markdown(run_id: str) -> Response:
    try:
        markdown = load_report_markdown(run_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"Eval markdown not found: {run_id}") from exc
    return Response(content=markdown, media_type="text/markdown; charset=utf-8")
