from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_session
from app.schemas.tool import ToolMetadata, ToolRequest, ToolResult
from app.tools.firewall import ToolFirewall
from app.tools.registry import default_registry

router = APIRouter()


@router.get("", response_model=list[ToolMetadata])
def list_tools() -> list[ToolMetadata]:
    return default_registry.list_metadata()


@router.post("/execute", response_model=ToolResult)
def execute_tool(payload: ToolRequest, session: Session = Depends(get_session)) -> ToolResult:
    result = ToolFirewall(registry=default_registry).intercept(payload, session=session)
    session.commit()
    return result
