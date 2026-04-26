from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

from sqlalchemy.orm import Session

from app.mcp.providers import (
    create_calendar_event_provider,
    create_task_provider,
    get_patient_context,
    get_workflow_history_provider,
    save_note_provider,
    send_telegram_message,
)
from app.models import ActionLog


@dataclass(frozen=True)
class McpTool:
    name: str
    description: str
    input_schema: dict[str, Any]
    output_schema: dict[str, Any]
    requires_approval: bool
    provider: str
    handler: Callable[..., dict[str, Any]]

    def public_schema(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": self.input_schema,
            "output_schema": self.output_schema,
            "requires_approval": self.requires_approval,
            "provider": self.provider,
        }


TOOLS: dict[str, McpTool] = {
    "patient.get_context": McpTool(
        name="patient.get_context",
        description="Fetch structured care context for a dependent before planning actions.",
        input_schema={"type": "object", "required": ["user_id", "dependent_name"], "properties": {"user_id": {"type": "integer"}, "dependent_name": {"type": "string"}}},
        output_schema={"type": "object", "properties": {"dependent_id": {"type": "integer"}, "medical_context": {"type": "string"}, "risk_flags": {"type": "array"}}},
        requires_approval=False,
        provider="SQLite patient context",
        handler=get_patient_context,
    ),
    "calendar.create_event": McpTool(
        name="calendar.create_event",
        description="Create a care appointment in Google Calendar when configured, with SQLite fallback.",
        input_schema={"type": "object", "required": ["dependent_id", "title", "start_time"], "properties": {"dependent_id": {"type": "integer"}, "title": {"type": "string"}, "start_time": {"type": "string"}, "end_time": {"type": "string"}}},
        output_schema={"type": "object", "properties": {"appointment_id": {"type": "integer"}, "external_ref": {"type": "string"}, "external_provider": {"type": "object"}}},
        requires_approval=True,
        provider="Google Calendar / SQLite fallback",
        handler=create_calendar_event_provider,
    ),
    "tasks.create_task": McpTool(
        name="tasks.create_task",
        description="Create a preparation task for the caregiver.",
        input_schema={"type": "object", "required": ["title"], "properties": {"dependent_id": {"type": "integer"}, "title": {"type": "string"}, "due_time": {"type": "string"}}},
        output_schema={"type": "object", "properties": {"task_id": {"type": "integer"}, "status": {"type": "string"}}},
        requires_approval=True,
        provider="SQLite task manager",
        handler=create_task_provider,
    ),
    "notes.save_note": McpTool(
        name="notes.save_note",
        description="Store doctor questions and visit notes.",
        input_schema={"type": "object", "required": ["title", "content"], "properties": {"dependent_id": {"type": "integer"}, "title": {"type": "string"}, "content": {"type": "string"}}},
        output_schema={"type": "object", "properties": {"note_id": {"type": "integer"}, "content_preview": {"type": "string"}}},
        requires_approval=True,
        provider="SQLite notes",
        handler=save_note_provider,
    ),
    "telegram.send_message": McpTool(
        name="telegram.send_message",
        description="Send caregiver workflow summaries through Telegram Bot API when configured.",
        input_schema={"type": "object", "required": ["text"], "properties": {"text": {"type": "string"}, "chat_id": {"type": "string"}}},
        output_schema={"type": "object", "properties": {"status": {"type": "string"}, "message_id": {"type": "integer"}, "external_provider": {"type": "object"}}},
        requires_approval=True,
        provider="Telegram Bot API / audit fallback",
        handler=send_telegram_message,
    ),
    "workflow.get_history": McpTool(
        name="workflow.get_history",
        description="Retrieve previous workflow runs for a user.",
        input_schema={"type": "object", "required": ["user_id"], "properties": {"user_id": {"type": "integer"}, "limit": {"type": "integer"}}},
        output_schema={"type": "object", "properties": {"count": {"type": "integer"}, "items": {"type": "array"}}},
        requires_approval=False,
        provider="SQLite workflow memory",
        handler=get_workflow_history_provider,
    ),
}


def list_tools() -> list[dict[str, Any]]:
    return [tool.public_schema() for tool in TOOLS.values()]


def call_tool(db: Session, tool_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    tool = TOOLS.get(tool_name)
    if not tool:
        raise ValueError(f"Unknown MCP tool: {tool_name}")
    if tool_name == "telegram.send_message":
        return tool.handler(**arguments)
    return tool.handler(db=db, **arguments)


def list_audit_actions(db: Session, workflow_id: str | None = None, limit: int = 50) -> dict[str, Any]:
    query = db.query(ActionLog)
    if workflow_id:
        query = query.filter(ActionLog.workflow_id == workflow_id)
    rows = query.order_by(ActionLog.created_at.desc()).limit(limit).all()
    return {
        "count": len(rows),
        "items": [
            {
                "workflow_id": row.workflow_id,
                "agent_name": row.agent_name,
                "action_type": row.action_type,
                "status": row.status,
                "created_at": row.created_at.isoformat() if row.created_at else None,
                "input": row.action_input,
                "output": row.action_output,
            }
            for row in rows
        ],
    }


TOOLS["audit.list_actions"] = McpTool(
    name="audit.list_actions",
    description="List persisted tool and agent audit events.",
    input_schema={"type": "object", "properties": {"workflow_id": {"type": "string"}, "limit": {"type": "integer"}}},
    output_schema={"type": "object", "properties": {"count": {"type": "integer"}, "items": {"type": "array"}}},
    requires_approval=False,
    provider="SQLite audit log",
    handler=list_audit_actions,
)


def plan_tool_calls(user_id: int, parsed_plan: dict[str, Any]) -> list[dict[str, Any]]:
    dependent_name = parsed_plan.get("dependent_name", "mom")
    calls: list[dict[str, Any]] = [
        {
            "agent": "CoordinatorAgent",
            "tool": "patient.get_context",
            "arguments": {"user_id": user_id, "dependent_name": dependent_name},
            "requires_approval": False,
        }
    ]
    appointment = parsed_plan.get("appointment")
    if appointment:
        calls.append(
            {
                "agent": "SchedulerAgent",
                "tool": "calendar.create_event",
                "arguments": {"title": appointment["title"], "start_time": appointment["start_time"]},
                "requires_approval": True,
            }
        )
    for task in parsed_plan.get("tasks", []):
        calls.append(
            {
                "agent": "TaskAgent",
                "tool": "tasks.create_task",
                "arguments": {"title": task["title"], "due_time": task.get("due_time")},
                "requires_approval": True,
            }
        )
    note = parsed_plan.get("note")
    if note:
        calls.append(
            {
                "agent": "NotesAgent",
                "tool": "notes.save_note",
                "arguments": {"title": note["title"], "content": note["content"]},
                "requires_approval": True,
            }
        )
    if parsed_plan.get("notify_telegram"):
        calls.append(
            {
                "agent": "NotificationAgent",
                "tool": "telegram.send_message",
                "arguments": {"text": "CareFlow workflow summary will be sent after execution."},
                "requires_approval": True,
            }
        )
    return calls

