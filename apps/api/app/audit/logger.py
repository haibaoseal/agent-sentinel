import hashlib
import json
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import AuditEvent
from app.security.secrets import sanitize_payload

GENESIS_HASH = "GENESIS"


def canonical_json(payload: dict[str, Any]) -> str:
    return json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def event_hash(prev_hash: str, payload: dict[str, Any]) -> str:
    digest = hashlib.sha256()
    digest.update(f"{prev_hash}{canonical_json(payload)}".encode())
    return digest.hexdigest()


class AuditLogger:
    def __init__(self, session: Session) -> None:
        self.session = session

    def write(
        self,
        *,
        task_id: str | None,
        event_type: str,
        actor_type: str,
        payload: dict[str, Any],
        actor_id: str | None = None,
    ) -> AuditEvent:
        sanitized_payload = sanitize_payload(payload)
        latest = self.session.scalars(
            select(AuditEvent)
            .where(AuditEvent.task_id == task_id)
            .order_by(AuditEvent.created_at.desc(), AuditEvent.id.desc())
            .limit(1)
        ).first()
        prev_hash = latest.event_hash if latest else GENESIS_HASH
        record = AuditEvent(
            task_id=task_id,
            event_type=event_type,
            actor_type=actor_type,
            actor_id=actor_id,
            payload_json=sanitized_payload,
            prev_hash=prev_hash,
            event_hash=event_hash(prev_hash, sanitized_payload),
        )
        self.session.add(record)
        self.session.flush()
        return record
