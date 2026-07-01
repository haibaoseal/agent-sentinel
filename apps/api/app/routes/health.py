from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import get_session
from app.policy.engine import PolicyEngine
from app.tools.registry import default_registry

router = APIRouter()


@router.get("/health")
def health() -> dict[str, str]:
    return {
        "status": "ok",
        "service": "agent-sentinel-api",
        "version": settings.version,
    }


@router.get("/health/deep")
def deep_health(session: Session = Depends(get_session)) -> dict[str, Any]:
    checks = {
        "database": _check_database(session),
        "policy_loaded": _check_policy_loaded(),
        "tool_registry_loaded": _check_tool_registry_loaded(),
        "demo_mode_enabled": _check_demo_mode_enabled(),
        "eval_report_dir_writable": _check_eval_report_dir_writable(),
        "agent_provider_mock": _check_agent_provider_mock(),
        "real_external_actions_disabled": _check_real_actions_disabled(),
        "secrets_required": {
            "status": "ok",
            "required": False,
            "detail": "Mock mode does not require external API keys or OAuth secrets.",
        },
    }
    status = "ok" if all(check["status"] == "ok" for check in checks.values()) else "degraded"
    return {
        "status": status,
        "service": "agent-sentinel-api",
        "version": settings.version,
        "environment": settings.app_env,
        "checks": checks,
    }


def _check_database(session: Session) -> dict[str, Any]:
    try:
        session.execute(text("select 1")).scalar_one()
        return {"status": "ok", "detail": "Database connection is available."}
    except Exception as exc:
        return {"status": "failed", "detail": str(exc)}


def _check_policy_loaded() -> dict[str, Any]:
    try:
        policy = PolicyEngine().policy
        tools = policy.get("tools", {})
        return {
            "status": "ok" if tools else "failed",
            "tool_rule_count": len(tools),
            "detail": "Policy rules loaded from default_policy.yaml.",
        }
    except Exception as exc:
        return {"status": "failed", "detail": str(exc)}


def _check_tool_registry_loaded() -> dict[str, Any]:
    try:
        tools = default_registry.list_metadata()
        return {
            "status": "ok" if tools else "failed",
            "tool_count": len(tools),
            "detail": "Mock tool registry is available.",
        }
    except Exception as exc:
        return {"status": "failed", "detail": str(exc)}


def _check_demo_mode_enabled() -> dict[str, Any]:
    return {
        "status": "ok" if settings.enable_demo_mode else "failed",
        "enabled": settings.enable_demo_mode,
    }


def _check_eval_report_dir_writable() -> dict[str, Any]:
    try:
        report_dir = Path(settings.eval_report_dir)
        report_dir.mkdir(parents=True, exist_ok=True)
        probe = report_dir / ".healthcheck"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink(missing_ok=True)
        return {
            "status": "ok",
            "path": str(report_dir),
            "detail": "Eval report directory is writable.",
        }
    except Exception as exc:
        return {"status": "failed", "path": settings.eval_report_dir, "detail": str(exc)}


def _check_agent_provider_mock() -> dict[str, Any]:
    return {
        "status": "ok" if settings.agent_provider == "mock" else "failed",
        "provider": settings.agent_provider,
    }


def _check_real_actions_disabled() -> dict[str, Any]:
    return {
        "status": "ok" if not settings.enable_real_external_actions else "failed",
        "enabled": settings.enable_real_external_actions,
    }
