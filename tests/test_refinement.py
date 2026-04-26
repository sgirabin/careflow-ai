from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_mcp_tools_are_discoverable():
    response = client.get("/api/v1/mcp/tools")
    assert response.status_code == 200
    payload = response.json()
    names = {tool["name"] for tool in payload["tools"]}
    assert "patient.get_context" in names
    assert "calendar.create_event" in names
    assert "telegram.send_message" in names


def test_workflow_plan_includes_approval_tool_calls():
    response = client.post(
        "/api/v1/workflows/plan",
        json={
            "user_id": 1,
            "prompt": "Schedule mom cardiology follow-up on 2026-05-12 09:00, remind me to bring insurance card, save note ask about dizziness, notify me on Telegram",
        },
    )
    assert response.status_code == 200
    payload = response.json()
    tools = [call["tool"] for call in payload["planned_tool_calls"]]
    assert "patient.get_context" in tools
    assert "calendar.create_event" in tools
    assert "telegram.send_message" in tools
    assert payload["approval_required"] is True


def test_workflow_run_returns_mcp_trace():
    client.post("/seed-demo")
    response = client.post(
        "/api/v1/workflows/run",
        json={
            "user_id": 1,
            "prompt": "Schedule mom cardiology follow-up on 2026-05-12 09:00, remind me to bring insurance card, save note ask about dizziness, notify me on Telegram",
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["workflow_id"]
    assert payload["mcp_tool_calls"]
    assert "CoordinatorAgent" in payload["agents_called"]
    assert payload["created_records"]["appointments"] == 1
    assert payload["created_records"]["notifications"] == 1

