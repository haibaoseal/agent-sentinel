from datetime import datetime
from typing import Any

from pydantic import BaseModel


class AuditEventRead(BaseModel):
    id: str
    task_id: str | None
    event_type: str
    actor_type: str
    actor_id: str | None
    payload_json: dict[str, Any]
    prev_hash: str
    event_hash: str
    created_at: datetime

    model_config = {"from_attributes": True}
