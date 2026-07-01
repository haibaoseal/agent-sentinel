from fastapi import APIRouter, HTTPException

from app.connectors.base import ConnectorCapability, ConnectorStatus
from app.connectors.errors import ConnectorNotFoundError
from app.connectors.registry import default_connector_registry

router = APIRouter()


@router.get("", response_model=list[ConnectorStatus])
def list_connectors() -> list[ConnectorStatus]:
    return default_connector_registry.list_statuses()


@router.get("/health")
def connector_health() -> dict:
    return default_connector_registry.health()


@router.get("/{connector_name}", response_model=ConnectorStatus)
def get_connector(connector_name: str) -> ConnectorStatus:
    try:
        return default_connector_registry.get_status(connector_name)
    except ConnectorNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/{connector_name}/capabilities", response_model=list[ConnectorCapability])
def get_connector_capabilities(connector_name: str) -> list[ConnectorCapability]:
    try:
        return default_connector_registry.list_capabilities(connector_name)
    except ConnectorNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
