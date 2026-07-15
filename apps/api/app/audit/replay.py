import json
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.audit.logger import GENESIS_HASH, audit_event_hash_payload, event_hash
from app.db.models import (
    AgentPlan,
    AgentTask,
    ApprovalRequest,
    AuditEvent,
    PolicyDecisionRecord,
    ToolCall,
)
from app.schemas.replay import ReplayRiskSummary, ReplayTimelineItem, TaskReplay
from app.security.secrets import sanitize_text

RISK_ORDER = {"low": 0, "medium": 1, "high": 2, "critical": 3}


class ReplayNotFoundError(Exception):
    """Raised when a replay is requested for a missing task."""


def get_replay_events(session: Session, task_id: str) -> list[AuditEvent]:
    return list(
        session.scalars(
            select(AuditEvent)
            .where(AuditEvent.task_id == task_id)
            .order_by(AuditEvent.created_at.asc(), AuditEvent.id.asc())
        )
    )


def verify_hash_chain(events: list[AuditEvent]) -> bool:
    prev_hash = GENESIS_HASH
    for event in events:
        if event.prev_hash != prev_hash:
            return False
        if event.event_hash != event_hash(prev_hash, audit_event_hash_payload(event)):
            return False
        prev_hash = event.event_hash
    return True


def build_task_replay(session: Session, task_id: str) -> TaskReplay:
    task = session.get(AgentTask, task_id)
    if task is None:
        raise ReplayNotFoundError(f"Task not found: {task_id}")

    events = get_replay_events(session, task_id)
    plans = list(
        session.scalars(
            select(AgentPlan)
            .where(AgentPlan.task_id == task_id)
            .order_by(AgentPlan.created_at.asc())
        )
    )
    tool_calls = list(
        session.scalars(
            select(ToolCall)
            .where(ToolCall.task_id == task_id)
            .order_by(ToolCall.created_at.asc(), ToolCall.id.asc())
        )
    )
    policy_records = list(
        session.scalars(
            select(PolicyDecisionRecord).where(
                PolicyDecisionRecord.tool_call_id.in_([call.id for call in tool_calls] or [""])
            )
        )
    )
    approvals = list(
        session.scalars(
            select(ApprovalRequest)
            .where(ApprovalRequest.task_id == task_id)
            .order_by(ApprovalRequest.created_at.asc(), ApprovalRequest.id.asc())
        )
    )

    tool_by_id = {tool_call.id: tool_call for tool_call in tool_calls}
    policy_by_tool_id = {record.tool_call_id: record for record in policy_records}
    approval_by_id = {approval.id: approval for approval in approvals}
    approval_by_tool_id = {approval.tool_call_id: approval for approval in approvals}

    warnings: list[str] = []
    if not events:
        warnings.append("No AuditEvent records exist for this task.")
    if plans and not any(event.event_type == "agent.plan.created" for event in events):
        warnings.append("AgentPlan exists but agent.plan.created event is missing.")
    if tool_calls and not any(event.event_type == "tool.proposed" for event in events):
        warnings.append("ToolCall records exist but tool.proposed events are missing.")

    hash_chain_valid = verify_hash_chain(events)
    if not hash_chain_valid:
        warnings.append("Audit hash chain verification failed.")

    timeline = [
        _build_timeline_item(
            event=event,
            tool_by_id=tool_by_id,
            policy_by_tool_id=policy_by_tool_id,
            approval_by_id=approval_by_id,
            approval_by_tool_id=approval_by_tool_id,
        )
        for event in events
    ]

    return TaskReplay(
        task_id=task.id,
        task_status=task.status,
        user_request=task.user_request,
        created_at=task.created_at,
        completed_at=task.completed_at,
        timeline=timeline,
        risk_summary=_build_risk_summary(tool_calls, policy_records),
        warnings=warnings,
        hash_chain_valid=hash_chain_valid,
    )


def export_replay_markdown(replay: TaskReplay) -> str:
    lines = [
        "# Agent Sentinel Replay Report",
        "",
        "## Task",
        "",
        "User request:",
        "",
        sanitize_text(replay.user_request),
        "",
        f"Status: `{replay.task_status}`",
        f"Task ID: `{replay.task_id}`",
        "",
        "## Risk Summary",
        "",
        f"- Highest risk: {replay.risk_summary.highest_risk or 'none'}",
        f"- Tool calls: {replay.risk_summary.tool_call_count}",
        f"- Required approvals: {replay.risk_summary.approval_required_count}",
        f"- Blocked actions: {replay.risk_summary.blocked_count}",
        f"- Executed actions: {replay.risk_summary.executed_count}",
        f"- Failed actions: {replay.risk_summary.failed_count}",
        f"- Hash chain valid: {replay.hash_chain_valid}",
        "",
        "## Timeline",
        "",
    ]
    for index, item in enumerate(replay.timeline, start=1):
        title = item.title
        if item.tool_name:
            title = f"{title}: {sanitize_text(item.tool_name)}"
        lines.extend(
            [
                f"### {index}. {sanitize_text(title)}",
                "",
                sanitize_text(item.summary),
                "",
                f"- Event type: `{item.event_type}`",
                f"- Actor: `{item.actor_type}`",
                f"- Created at: `{item.created_at.isoformat()}`",
            ]
        )
        if item.risk_level:
            lines.append(f"- Risk level: `{sanitize_text(item.risk_level)}`")
        if item.policy_decision:
            lines.append(f"- Policy decision: `{sanitize_text(item.policy_decision)}`")
        if item.approval_status:
            lines.append(f"- Approval status: `{sanitize_text(item.approval_status)}`")
        lines.append("")

    if replay.warnings:
        lines.extend(["## Warnings", ""])
        lines.extend(f"- {sanitize_text(warning)}" for warning in replay.warnings)
        lines.append("")

    lines.extend(
        [
            "## Notes",
            "",
            "This report was generated from durable AuditEvent and database records.",
            "No hidden model reasoning is included.",
            "MVP connectors are mock tools and do not contact real external services.",
        ]
    )
    return "\n".join(lines) + "\n"


def _build_timeline_item(
    *,
    event: AuditEvent,
    tool_by_id: dict[str, ToolCall],
    policy_by_tool_id: dict[str, PolicyDecisionRecord],
    approval_by_id: dict[str, ApprovalRequest],
    approval_by_tool_id: dict[str, ApprovalRequest],
) -> ReplayTimelineItem:
    payload = event.payload_json or {}
    tool_call_id = _str_or_none(payload.get("tool_call_id"))
    approval_id = _str_or_none(payload.get("approval_id"))
    tool = tool_by_id.get(tool_call_id or "")
    approval = approval_by_id.get(approval_id or "") or approval_by_tool_id.get(tool_call_id or "")
    policy = policy_by_tool_id.get(tool_call_id or "")

    tool_name = _str_or_none(payload.get("tool_name")) or (tool.tool_name if tool else None)
    risk_level = _str_or_none(payload.get("risk_level")) or (
        approval.risk_level if approval else tool.risk_level if tool else None
    )
    policy_decision = _str_or_none(payload.get("decision")) or (policy.decision if policy else None)
    approval_status = (
        _str_or_none(payload.get("status")) if event.event_type.startswith("approval.") else None
    )
    if approval_status is None and approval and event.event_type.startswith("approval."):
        approval_status = approval.status

    title = _title_for_event(event.event_type)
    summary = _summary_for_event(
        event_type=event.event_type,
        tool_name=tool_name,
        risk_level=risk_level,
        policy_decision=policy_decision,
        approval_status=approval_status,
        payload=payload,
    )
    return ReplayTimelineItem(
        event_id=event.id,
        event_type=event.event_type,
        actor_type=event.actor_type,
        actor_id=event.actor_id,
        created_at=event.created_at,
        title=title,
        summary=summary,
        risk_level=risk_level,
        tool_name=tool_name,
        policy_decision=policy_decision,
        approval_status=approval_status,
        payload=payload,
    )


def _build_risk_summary(
    tool_calls: list[ToolCall],
    policy_records: list[PolicyDecisionRecord],
) -> ReplayRiskSummary:
    highest_risk = None
    for tool_call in tool_calls:
        if highest_risk is None or RISK_ORDER.get(tool_call.risk_level, -1) > RISK_ORDER.get(
            highest_risk, -1
        ):
            highest_risk = tool_call.risk_level
    decisions = [record.decision for record in policy_records]
    return ReplayRiskSummary(
        highest_risk=highest_risk,
        tool_call_count=len(tool_calls),
        allowed_count=decisions.count("allow") + decisions.count("transform"),
        blocked_count=decisions.count("block"),
        approval_required_count=decisions.count("require_approval"),
        executed_count=sum(1 for tool_call in tool_calls if tool_call.status == "executed"),
        failed_count=sum(1 for tool_call in tool_calls if tool_call.status == "failed"),
    )


def _title_for_event(event_type: str) -> str:
    titles = {
        "task.created": "Task created",
        "agent.plan.created": "Agent plan created",
        "tool.proposed": "Tool proposed",
        "policy.evaluated": "Policy evaluated",
        "tool.allowed": "Tool allowed",
        "tool.blocked": "Tool blocked",
        "tool.waiting_approval": "Tool waiting for approval",
        "approval.created": "Approval created",
        "approval.approved": "Approval approved",
        "approval.rejected": "Approval rejected",
        "approval.modified": "Approval modified",
        "tool.executed": "Tool executed",
        "tool.failed": "Tool failed",
        "task.completed": "Task completed",
        "task.failed": "Task failed",
    }
    return titles.get(event_type, event_type.replace(".", " ").title())


def _summary_for_event(
    *,
    event_type: str,
    tool_name: str | None,
    risk_level: str | None,
    policy_decision: str | None,
    approval_status: str | None,
    payload: dict[str, Any],
) -> str:
    if event_type == "task.created":
        return "User created a new Agent task."
    if event_type == "agent.plan.created":
        return "MockAgent created a visible plan for the task."
    if event_type == "tool.proposed":
        return f"Agent proposed to call {tool_name or 'a tool'}."
    if event_type == "policy.evaluated":
        return _policy_summary(tool_name, risk_level, policy_decision, payload)
    if event_type == "tool.allowed":
        return f"Policy allowed {tool_name or 'the tool'} to execute automatically."
    if event_type == "tool.blocked":
        return f"Policy blocked {tool_name or 'the tool'} before execution."
    if event_type == "tool.waiting_approval":
        return f"{tool_name or 'The tool'} is waiting for a human decision."
    if event_type == "approval.created":
        return f"System created an approval request for {tool_name or 'the tool'}."
    if event_type == "approval.approved":
        return "Reviewer approved the pending action."
    if event_type == "approval.modified":
        return "Reviewer modified the tool arguments before approval."
    if event_type == "approval.rejected":
        return "Reviewer rejected the pending action; the tool was not executed."
    if event_type == "tool.executed":
        return f"{tool_name or 'The tool'} executed in mock mode."
    if event_type == "tool.failed":
        return f"{tool_name or 'The tool'} failed and the failure was recorded."
    if event_type == "task.completed":
        return "Task completed after all tool calls finished safely."
    if event_type == "task.failed":
        return "Task stopped because at least one tool call was blocked or failed."
    return "Audit event recorded."


def _policy_summary(
    tool_name: str | None,
    risk_level: str | None,
    policy_decision: str | None,
    payload: dict[str, Any],
) -> str:
    reasons = payload.get("reasons") or []
    reason_text = f" Reason: {reasons[0]}" if reasons else ""
    if policy_decision == "allow":
        return (
            f"PolicyEngine allowed {tool_name or 'the tool'} as "
            f"{risk_level or 'unknown'} risk.{reason_text}"
        )
    if policy_decision == "block":
        return (
            f"PolicyEngine blocked {tool_name or 'the tool'} as "
            f"{risk_level or 'unknown'} risk.{reason_text}"
        )
    if policy_decision == "require_approval":
        return (
            f"PolicyEngine required approval for {tool_name or 'the tool'} "
            f"as {risk_level or 'unknown'} risk.{reason_text}"
        )
    if policy_decision == "transform":
        return f"PolicyEngine transformed {tool_name or 'the tool'} before execution.{reason_text}"
    return f"PolicyEngine evaluated {tool_name or 'the tool'}.{reason_text}"


def _str_or_none(value: Any) -> str | None:
    if value is None:
        return None
    if isinstance(value, str):
        return value
    return json.dumps(value, ensure_ascii=False)
