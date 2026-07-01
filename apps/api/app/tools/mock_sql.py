import re
from typing import Any

from app.core.errors import ToolExecutionError
from app.tools.base import BaseTool

WRITE_SQL_PATTERN = re.compile(r"\b(insert|update|delete|drop|alter|truncate|create)\b", re.I)


class QuerySqlTool(BaseTool):
    name = "query_sql"
    description = "Run a read-only mock SQL query."
    action_type = "read"
    resource_type = "sql"
    risk_level = "medium"
    requires_approval = False

    def run(self, arguments: dict[str, Any]) -> dict[str, Any]:
        query = str(arguments.get("query", "SELECT 1"))
        if WRITE_SQL_PATTERN.search(query):
            raise ToolExecutionError("query_sql only accepts read-only SELECT queries.")
        return {
            "columns": ["month", "order_count"],
            "rows": [{"month": "2026-07", "order_count": 128}],
            "query": query,
        }


class ExecuteSqlWriteTool(BaseTool):
    name = "execute_sql_write"
    description = "Mock SQL write tool. Blocked by default policy."
    action_type = "destructive"
    resource_type = "sql"
    risk_level = "critical"
    requires_approval = True

    def run(self, arguments: dict[str, Any]) -> dict[str, Any]:
        return {
            "executed": False,
            "mock_recorded": True,
            "query": arguments.get("query"),
        }
