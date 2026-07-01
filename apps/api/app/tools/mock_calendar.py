from typing import Any

from app.tools.base import BaseTool

SEED_EVENTS = [
    {"id": "cal-001", "title": "AI Safety Seminar", "start": "2026-07-03T14:00:00+08:00"},
    {"id": "cal-002", "title": "Project sync", "start": "2026-07-04T10:00:00+08:00"},
]


class ReadCalendarTool(BaseTool):
    name = "read_calendar"
    description = "Read mock calendar events."
    action_type = "read"
    resource_type = "calendar"
    risk_level = "low"
    requires_approval = False

    def run(self, arguments: dict[str, Any]) -> dict[str, Any]:
        return {"events": SEED_EVENTS}


class CreateCalendarDraftTool(BaseTool):
    name = "create_calendar_draft"
    description = "Create a mock calendar invitation draft."
    action_type = "write"
    resource_type = "calendar"
    risk_level = "medium"
    requires_approval = False

    def run(self, arguments: dict[str, Any]) -> dict[str, Any]:
        return {
            "draft_id": "draft-calendar-001",
            "title": arguments.get("title", "Untitled meeting"),
            "attendees": arguments.get("attendees", []),
            "start": arguments.get("start"),
        }


class SendCalendarInviteTool(BaseTool):
    name = "send_calendar_invite"
    description = "Mock calendar invite send. No real invite is sent in MVP."
    action_type = "external_send"
    resource_type = "calendar"
    risk_level = "high"
    requires_approval = True

    def run(self, arguments: dict[str, Any]) -> dict[str, Any]:
        return {
            "sent": False,
            "mock_recorded": True,
            "attendees": arguments.get("attendees", []),
        }
