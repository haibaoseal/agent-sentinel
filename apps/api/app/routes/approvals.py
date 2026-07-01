from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.approvals.service import ApprovalService
from app.db.session import get_session
from app.schemas.approval import (
    ApprovalActionRequest,
    ApprovalCardRead,
    ApprovalDecisionRequest,
    ApprovalModifyRequest,
)
from app.schemas.tool import ToolResult

router = APIRouter()


@router.get("", response_model=list[ApprovalCardRead])
def list_approvals(session: Session = Depends(get_session)) -> list[ApprovalCardRead]:
    service = ApprovalService(session)
    return [service.to_card(approval) for approval in service.list_approvals()]


@router.get("/pending", response_model=list[ApprovalCardRead])
def list_pending_approvals(session: Session = Depends(get_session)) -> list[ApprovalCardRead]:
    service = ApprovalService(session)
    return [service.to_card(approval) for approval in service.list_pending_approvals()]


@router.get("/{approval_id}", response_model=ApprovalCardRead)
def get_approval(approval_id: str, session: Session = Depends(get_session)) -> ApprovalCardRead:
    service = ApprovalService(session)
    approval = service.get_approval(approval_id)
    if approval is None:
        raise HTTPException(status_code=404, detail="Approval request not found")
    return service.to_card(approval)


@router.post("/{approval_id}/approve", response_model=ToolResult)
def approve(
    approval_id: str,
    payload: ApprovalActionRequest,
    session: Session = Depends(get_session),
) -> ToolResult:
    result = ApprovalService(session).approve_request(
        approval_id,
        reviewer_id=payload.reviewer_id,
        comment=payload.comment,
    )
    session.commit()
    return result


@router.post("/{approval_id}/reject", response_model=ToolResult)
def reject(
    approval_id: str,
    payload: ApprovalActionRequest,
    session: Session = Depends(get_session),
) -> ToolResult:
    result = ApprovalService(session).reject(
        approval_id,
        reviewer_id=payload.reviewer_id,
        review_comment=payload.comment,
    )
    session.commit()
    return result


@router.post("/{approval_id}/approve-with-modifications", response_model=ToolResult)
def approve_with_modifications(
    approval_id: str,
    payload: ApprovalModifyRequest,
    session: Session = Depends(get_session),
) -> ToolResult:
    result = ApprovalService(session).approve_with_modifications(
        approval_id,
        reviewer_id=payload.reviewer_id,
        modified_arguments=payload.modified_arguments,
        comment=payload.comment,
    )
    session.commit()
    return result


@router.post("/{approval_id}/approve-legacy", response_model=ToolResult)
def approve_legacy(
    approval_id: str,
    payload: ApprovalDecisionRequest,
    session: Session = Depends(get_session),
) -> ToolResult:
    result = ApprovalService(session).approve(
        approval_id,
        reviewer_id=payload.reviewer_id,
        review_comment=payload.review_comment,
        modified_arguments=payload.modified_arguments,
    )
    session.commit()
    return result
