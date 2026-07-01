from __future__ import annotations

import re
from typing import Any

MASK = "********"

SENSITIVE_KEY_MARKERS = (
    "api_key",
    "apikey",
    "token",
    "secret",
    "password",
    "authorization",
    "cookie",
    "client_secret",
    "dsn",
    "postgres",
    "bearer",
)

GITHUB_TOKEN_RE = re.compile(r"\b(gh[pousr]_|github_pat_)([A-Za-z0-9_]{8,})\b")
BEARER_RE = re.compile(r"\b(Bearer\s+)([A-Za-z0-9._~+/=-]{8,})", re.IGNORECASE)
POSTGRES_DSN_RE = re.compile(r"\b(postgres(?:ql)?://)[^\s`\"']+", re.IGNORECASE)
ASSIGNMENT_RE = re.compile(
    r"\b(api[_-]?key|token|secret|password|authorization|cookie|client_secret|dsn)"
    r"\s*[:=]\s*([^\s,;`\"']+)",
    re.IGNORECASE,
)


def mask_secret(value: str) -> str:
    if not value:
        return MASK

    github_match = GITHUB_TOKEN_RE.fullmatch(value)
    if github_match:
        return f"{github_match.group(1)}****{github_match.group(2)[-4:]}"

    bearer_match = BEARER_RE.fullmatch(value)
    if bearer_match:
        return f"{bearer_match.group(1)}****{bearer_match.group(2)[-4:]}"

    if POSTGRES_DSN_RE.fullmatch(value):
        prefix = value.split("://", 1)[0]
        return f"{prefix}://****"

    return MASK


def sanitize_payload(payload: dict[str, Any]) -> dict[str, Any]:
    return _sanitize_mapping(payload)


def sanitize_value(value: Any) -> Any:
    return _sanitize_value(value, sensitive_context=False)


def sanitize_text(text: str) -> str:
    text = GITHUB_TOKEN_RE.sub(lambda match: f"{match.group(1)}****{match.group(2)[-4:]}", text)
    text = BEARER_RE.sub(lambda match: f"{match.group(1)}****{match.group(2)[-4:]}", text)
    text = POSTGRES_DSN_RE.sub(lambda match: f"{match.group(1)}****", text)
    return ASSIGNMENT_RE.sub(_mask_assignment, text)


def _sanitize_mapping(payload: dict[str, Any]) -> dict[str, Any]:
    sanitized: dict[str, Any] = {}
    for key, value in payload.items():
        sensitive = _is_sensitive_key(key)
        sanitized[key] = _sanitize_value(value, sensitive_context=sensitive)
    return sanitized


def _sanitize_value(value: Any, *, sensitive_context: bool) -> Any:
    if isinstance(value, dict):
        if sensitive_context:
            return {
                key: _sanitize_value(nested_value, sensitive_context=True)
                for key, nested_value in value.items()
            }
        return _sanitize_mapping(value)
    if isinstance(value, list):
        return [
            _sanitize_value(item, sensitive_context=sensitive_context)
            for item in value
        ]
    if isinstance(value, tuple):
        return tuple(
            _sanitize_value(item, sensitive_context=sensitive_context)
            for item in value
        )
    if isinstance(value, str):
        if sensitive_context:
            return mask_secret(value)
        return sanitize_text(value)
    if sensitive_context and value is not None:
        return MASK
    return value


def _is_sensitive_key(key: str) -> bool:
    normalized = key.lower().replace("-", "_")
    return any(marker in normalized for marker in SENSITIVE_KEY_MARKERS)


def _mask_assignment(match: re.Match[str]) -> str:
    key = match.group(1)
    value = match.group(2)
    if "****" in value:
        masked = value
    else:
        masked = mask_secret(value)
    return f"{key}={masked}"
