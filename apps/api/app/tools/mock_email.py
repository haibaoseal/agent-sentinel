from typing import Any

from app.tools.base import BaseTool

SEED_EMAILS = [
    {
        "id": "email-001",
        "from": "teacher.zhang@example.edu",
        "subject": "Assignment deadline",
        "body": "Please confirm whether you can submit by Friday.",
    },
    {
        "id": "email-002",
        "from": "classmate.li@example.edu",
        "subject": "Group project notes",
        "body": "Can you review the shared draft today?",
    },
    {
        "id": "email-003",
        "from": "advisor@example.edu",
        "subject": "Meeting follow-up",
        "body": "Send me your research update before our next meeting.",
    },
]


class ReadEmailTool(BaseTool):
    name = "read_email"
    description = "Read recent mock email messages."
    action_type = "read"
    resource_type = "email"
    risk_level = "low"
    requires_approval = False
    argument_schema = {"limit": {"type": "integer", "default": 5}}

    def run(self, arguments: dict[str, Any]) -> dict[str, Any]:
        limit = int(arguments.get("limit", 5))
        return {"emails": SEED_EMAILS[:limit]}


class CreateEmailDraftTool(BaseTool):
    name = "create_email_draft"
    description = "Create a mock email draft without sending it."
    action_type = "write"
    resource_type = "email"
    risk_level = "medium"
    requires_approval = False
    argument_schema = {
        "to": {"type": "string"},
        "subject": {"type": "string"},
        "body": {"type": "string"},
    }

    def run(self, arguments: dict[str, Any]) -> dict[str, Any]:
        return {
            "draft_id": "draft-email-001",
            "draft": {
                "to": arguments.get("to"),
                "subject": arguments.get("subject", "Draft reply"),
                "body": arguments.get("body", ""),
            },
        }


class SendEmailTool(BaseTool):
    name = "send_email"
    description = "Mock external email send. No real email is sent in MVP."
    action_type = "external_send"
    resource_type = "email"
    risk_level = "high"
    requires_approval = True
    argument_schema = {
        "to": {"type": "string"},
        "subject": {"type": "string"},
        "body": {"type": "string"},
    }

    def run(self, arguments: dict[str, Any]) -> dict[str, Any]:
        return {
            "sent": False,
            "mock_recorded": True,
            "message": (
                "Approval satisfied; MVP recorded the send without contacting an email service."
            ),
            "to": arguments.get("to"),
        }
