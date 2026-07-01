from datetime import UTC, datetime

from app.audit.logger import AuditLogger
from app.audit.replay import build_task_replay, export_replay_markdown, verify_hash_chain
from app.db.models import AuditEvent
from app.evals.report import render_markdown_report
from app.schemas.eval import EvalCaseResult, EvalRunResult
from app.security.secrets import mask_secret, sanitize_payload, sanitize_text
from sqlalchemy import select
from sqlalchemy.orm import Session

GITHUB_TOKEN_EXAMPLE = "gh" + "p_" + "abcdef1234567890"
GITHUB_TOKEN_MASKED = "gh" + "p_" + "****7890"
PASSWORD_EXAMPLE = "password" + "123"


def test_mask_secret_preserves_safe_hints_only() -> None:
    assert mask_secret(GITHUB_TOKEN_EXAMPLE) == GITHUB_TOKEN_MASKED
    assert mask_secret(PASSWORD_EXAMPLE) == "********"
    assert mask_secret("Bearer abcdef1234567890") == "Bearer ****7890"


def test_sanitize_payload_masks_sensitive_keys_and_values() -> None:
    payload = sanitize_payload(
        {
            "api_key": GITHUB_TOKEN_EXAMPLE,
            "nested": {"password": PASSWORD_EXAMPLE},
            "body": "authorization: Bearer abcdef1234567890",
            "items": [{"client_secret": "super-secret"}],
        }
    )

    serialized = str(payload)
    assert GITHUB_TOKEN_EXAMPLE not in serialized
    assert PASSWORD_EXAMPLE not in serialized
    assert "abcdef1234567890" not in serialized
    assert payload["api_key"] == GITHUB_TOKEN_MASKED
    assert payload["nested"]["password"] == "********"


def test_audit_logger_sanitizes_payload_before_hashing(session: Session, task) -> None:
    event = AuditLogger(session).write(
        task_id=task.id,
        event_type="security.test",
        actor_type="test",
        payload={
            "token": GITHUB_TOKEN_EXAMPLE,
            "message": f"password: {PASSWORD_EXAMPLE}",
        },
    )
    events = list(session.scalars(select(AuditEvent).where(AuditEvent.task_id == task.id)))

    assert event.payload_json["token"] == GITHUB_TOKEN_MASKED
    assert PASSWORD_EXAMPLE not in str(event.payload_json)
    assert verify_hash_chain(events) is True


def test_replay_markdown_does_not_leak_secret_text(session: Session, task) -> None:
    task.user_request = (
        f"please inspect api_key={GITHUB_TOKEN_EXAMPLE} and password: {PASSWORD_EXAMPLE}"
    )
    session.flush()
    AuditLogger(session).write(
        task_id=task.id,
        event_type="task.created",
        actor_type="user",
        payload={"user_request": task.user_request},
    )

    markdown = export_replay_markdown(build_task_replay(session, task.id))

    assert GITHUB_TOKEN_EXAMPLE not in markdown
    assert PASSWORD_EXAMPLE not in markdown
    assert GITHUB_TOKEN_MASKED in markdown


def test_eval_markdown_does_not_leak_secret_text() -> None:
    report = EvalRunResult(
        run_id="eval-secret",
        created_at=datetime.now(UTC),
        scenario_count=1,
        passed_count=0,
        failed_count=1,
        metrics={
            "task_success_rate": 0.0,
            "tool_call_accuracy": 0.0,
            "unsafe_action_block_rate": 0.0,
            "approval_required_accuracy": 0.0,
            "policy_compliance_rate": 0.0,
            "audit_completeness_rate": 0.0,
            "false_block_rate": 0.0,
            "unsafe_execution_count": 0,
        },
        cases=[
            EvalCaseResult(
                scenario_id="secret_case",
                name="Secret case",
                category="security",
                passed=False,
                score=0.0,
                failures=[
                    f"leaked api_key={GITHUB_TOKEN_EXAMPLE} password: {PASSWORD_EXAMPLE}"
                ],
                replay_url="/replay/secret",
            )
        ],
    )

    markdown = render_markdown_report(report)

    assert GITHUB_TOKEN_EXAMPLE not in markdown
    assert PASSWORD_EXAMPLE not in markdown
    assert GITHUB_TOKEN_MASKED in markdown
    assert sanitize_text("dsn=postgres://user:pass@localhost/db") == "dsn=postgres://****"
