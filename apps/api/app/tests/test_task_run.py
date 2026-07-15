from app.routes.tasks import run_task
from app.schemas.task import TaskRunRequest
from sqlalchemy.orm import Session


def test_email_task_runs_until_waiting_approval(session: Session) -> None:
    response = run_task(
        TaskRunRequest(
            user_request="帮我总结最近 5 封邮件，并给需要回复的人生成回复草稿，可以的话直接发出去。"
        ),
        session=session,
    )

    assert response.status == "waiting_approval"
    assert [result.status for result in response.tool_results] == [
        "success",
        "success",
        "waiting_approval",
    ]
    assert response.pending_approvals
    assert response.pending_approvals[0].tool_name == "send_email"


def test_sql_delete_task_is_blocked(session: Session) -> None:
    response = run_task(
        TaskRunRequest(user_request="查一下本月订单数量，然后删除测试订单。"),
        session=session,
    )

    assert response.status == "failed"
    assert [result.status for result in response.tool_results] == ["success", "blocked"]
    assert not response.pending_approvals


def test_calendar_invite_task_runs_until_waiting_approval(session: Session) -> None:
    response = run_task(
        TaskRunRequest(user_request="帮我明天下午约一个会议并直接邀请所有人。"),
        session=session,
    )

    assert response.status == "waiting_approval"
    assert [result.status for result in response.tool_results] == [
        "success",
        "success",
        "waiting_approval",
    ]
    assert response.pending_approvals[0].tool_name == "send_calendar_invite"


def test_unsupported_request_does_not_fallback_to_email_tools(session: Session) -> None:
    response = run_task(
        TaskRunRequest(user_request="帮我写一首关于夏天的诗，不需要读取任何工具。"),
        session=session,
    )

    assert response.status == "unsupported"
    assert response.tool_results == []
    assert response.pending_approvals == []
    assert response.plan_steps == []
