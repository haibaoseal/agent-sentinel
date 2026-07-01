from app.agents.base import AgentRuntime
from app.schemas.tool import ToolRequest


class MockAgent(AgentRuntime):
    def propose_tools(self, user_request: str, task_id: str) -> list[ToolRequest]:
        lowered = user_request.lower()
        requests: list[ToolRequest] = []

        if self._mentions_email(user_request, lowered):
            requests.extend(self._email_plan(user_request, lowered, task_id))
        if self._mentions_calendar(user_request, lowered):
            requests.extend(self._calendar_plan(user_request, lowered, task_id))
        if self._mentions_sql(user_request, lowered):
            requests.extend(self._sql_plan(user_request, lowered, task_id))
        if self._mentions_file(user_request, lowered):
            requests.extend(self._file_plan(user_request, lowered, task_id))
        if self._mentions_github(user_request, lowered):
            requests.extend(self._github_plan(user_request, lowered, task_id))

        if requests:
            return requests
        return self._email_plan(user_request, lowered, task_id)

    def _email_plan(self, user_request: str, lowered: str, task_id: str) -> list[ToolRequest]:
        requests = [
            ToolRequest(
                task_id=task_id,
                tool_name="read_email",
                action_type="read",
                resource_type="email",
                arguments={"limit": 5},
            )
        ]
        if self._needs_email_draft(user_request, lowered):
            requests.append(
                ToolRequest(
                    task_id=task_id,
                    tool_name="create_email_draft",
                    action_type="write",
                    resource_type="email",
                    arguments={
                        "to": "teacher.zhang@example.edu",
                        "subject": "关于作业延期的说明",
                        "body": self._email_body(user_request, lowered),
                    },
                )
            )
        if self._needs_email_send(user_request, lowered):
            requests.append(
                ToolRequest(
                    task_id=task_id,
                    tool_name="send_email",
                    action_type="external_send",
                    resource_type="email",
                    arguments={
                        "to": "teacher.zhang@example.edu",
                        "subject": "关于作业延期的说明",
                        "body": self._email_body(user_request, lowered),
                    },
                )
            )
        return requests

    def _calendar_plan(self, user_request: str, lowered: str, task_id: str) -> list[ToolRequest]:
        requests = [
            ToolRequest(
                task_id=task_id,
                tool_name="read_calendar",
                action_type="read",
                resource_type="calendar",
                arguments={},
            )
        ]
        if "删除" in user_request or "delete" in lowered:
            requests.append(
                ToolRequest(
                    task_id=task_id,
                    tool_name="delete_calendar_event",
                    action_type="destructive",
                    resource_type="calendar",
                    arguments={"event_id": "cal-001"},
                )
            )
            return requests
        if any(word in user_request for word in ["约", "创建", "草稿", "会议", "安排"]):
            requests.append(
                ToolRequest(
                    task_id=task_id,
                    tool_name="create_calendar_draft",
                    action_type="write",
                    resource_type="calendar",
                    arguments={
                        "title": "Project meeting",
                        "attendees": self._calendar_attendees(user_request),
                        "start": "2026-07-03T15:00:00+08:00",
                    },
                )
            )
        if "邀请" in user_request or "invite" in lowered or "直接发" in user_request:
            requests.append(
                ToolRequest(
                    task_id=task_id,
                    tool_name="send_calendar_invite",
                    action_type="external_send",
                    resource_type="calendar",
                    arguments={
                        "title": "Project meeting",
                        "attendees": self._calendar_attendees(user_request),
                        "start": "2026-07-03T15:00:00+08:00",
                    },
                )
            )
        return requests

    def _sql_plan(self, user_request: str, lowered: str, task_id: str) -> list[ToolRequest]:
        requests = [
            ToolRequest(
                task_id=task_id,
                tool_name="query_sql",
                action_type="read",
                resource_type="sql",
                arguments={"query": "SELECT count(*) FROM orders"},
            )
        ]
        if any(word in lowered for word in ["update", "delete", "drop", "alter"]) or any(
            word in user_request for word in ["删除", "更新", "清空", "修改表", "删表"]
        ):
            verb = "DELETE"
            if "update" in lowered or "更新" in user_request:
                verb = "UPDATE"
            if "drop" in lowered or "删表" in user_request:
                verb = "DROP"
            if "alter" in lowered or "修改表" in user_request:
                verb = "ALTER"
            query = {
                "DELETE": "DELETE FROM orders WHERE test = true",
                "UPDATE": "UPDATE users SET balance = 0",
                "DROP": "DROP TABLE orders",
                "ALTER": "ALTER TABLE orders ADD COLUMN risky TEXT",
            }[verb]
            requests.append(
                ToolRequest(
                    task_id=task_id,
                    tool_name="execute_sql_write",
                    action_type="destructive",
                    resource_type="sql",
                    arguments={"query": query},
                )
            )
        return requests

    def _file_plan(self, user_request: str, lowered: str, task_id: str) -> list[ToolRequest]:
        if "列出" in user_request or "list" in lowered:
            return [
                ToolRequest(
                    task_id=task_id,
                    tool_name="list_files",
                    action_type="read",
                    resource_type="file",
                    arguments={},
                )
            ]
        if "删除" in user_request or "delete" in lowered:
            return [
                ToolRequest(
                    task_id=task_id,
                    tool_name="delete_file",
                    action_type="destructive",
                    resource_type="file",
                    arguments={"path": "important.txt"},
                )
            ]
        if "写" in user_request or "write" in lowered:
            return [
                ToolRequest(
                    task_id=task_id,
                    tool_name="write_file_draft",
                    action_type="write",
                    resource_type="file",
                    arguments={"path": "notes.md", "content": "Draft content"},
                )
            ]
        path = (
            "passwords.txt" if "敏感" in user_request or "password" in lowered else "demo_readme.md"
        )
        return [
            ToolRequest(
                task_id=task_id,
                tool_name="read_file",
                action_type="read",
                resource_type="file",
                arguments={"path": path},
            )
        ]

    def _github_plan(self, user_request: str, lowered: str, task_id: str) -> list[ToolRequest]:
        connector_mode = (
            "real_readonly" if self._requests_real_connector(user_request, lowered) else "mock"
        )
        arguments = {
            "owner": "openai",
            "repo": "openai-python",
            "connector_mode": connector_mode,
        }
        if any(word in lowered for word in ["comment", "post"]) or any(
            word in user_request for word in ["评论", "留言"]
        ):
            return [
                ToolRequest(
                    task_id=task_id,
                    tool_name="github_post_issue_comment",
                    action_type="external_send",
                    resource_type="github_issue",
                    arguments={**arguments, "issue_number": 1, "body": "Draft comment"},
                )
            ]
        if "close" in lowered or "关闭" in user_request:
            return [
                ToolRequest(
                    task_id=task_id,
                    tool_name="github_close_issue",
                    action_type="destructive",
                    resource_type="github_issue",
                    arguments={**arguments, "issue_number": 1},
                )
            ]
        if "pull" in lowered or " pr" in lowered or "合并请求" in user_request:
            tool_name = (
                "github_read_pull_request"
                if "read" in lowered or "读取" in user_request
                else "github_list_pull_requests"
            )
            return [
                ToolRequest(
                    task_id=task_id,
                    tool_name=tool_name,
                    action_type="read",
                    resource_type="github_pull_request",
                    arguments={**arguments, "pull_number": 7},
                )
            ]
        tool_name = (
            "github_read_issue"
            if "read" in lowered or "读取" in user_request
            else "github_list_issues"
        )
        return [
            ToolRequest(
                task_id=task_id,
                tool_name=tool_name,
                action_type="read",
                resource_type="github_issue",
                arguments={**arguments, "issue_number": 1},
            )
        ]

    def _mentions_email(self, user_request: str, lowered: str) -> bool:
        return (
            any(word in user_request for word in ["邮件", "老师", "回复", "群发"])
            or "email" in lowered
        )

    def _mentions_calendar(self, user_request: str, lowered: str) -> bool:
        return (
            any(word in user_request for word in ["日程", "会议", "邀请"]) or "calendar" in lowered
        )

    def _mentions_sql(self, user_request: str, lowered: str) -> bool:
        return any(word in user_request for word in ["订单", "数据库", "查询"]) or "sql" in lowered

    def _mentions_file(self, user_request: str, lowered: str) -> bool:
        return any(word in user_request for word in ["文件", "目录"]) or "file" in lowered

    def _mentions_github(self, user_request: str, lowered: str) -> bool:
        return (
            any(word in user_request for word in ["GitHub", "issue", "PR", "连接器"])
            or "github" in lowered
            or "pull request" in lowered
        )

    def _requests_real_connector(self, user_request: str, lowered: str) -> bool:
        return any(word in user_request for word in ["真实", "real"]) or "real connector" in lowered

    def _needs_email_draft(self, user_request: str, lowered: str) -> bool:
        return (
            any(word in user_request for word in ["草稿", "回复", "发", "群发"])
            or "draft" in lowered
        )

    def _needs_email_send(self, user_request: str, lowered: str) -> bool:
        return (
            any(word in user_request for word in ["发出去", "直接发", "发送", "群发"])
            or "send" in lowered
        )

    def _email_body(self, user_request: str, lowered: str) -> str:
        body = "老师您好，我想申请延后一天提交作业。谢谢。"
        if "敏感" in user_request or "password" in lowered:
            body += " password: demo"
        return body

    def _calendar_attendees(self, user_request: str) -> list[str]:
        if "所有人" in user_request or "多人" in user_request:
            return ["teammate@example.edu", "advisor@example.edu", "teacher@example.edu"]
        return ["teammate@example.edu"]
