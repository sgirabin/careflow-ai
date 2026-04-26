# CareFlow AI Presentation Script

## Opening

CareFlow AI is our Track 2 submission for connecting AI agents to real-world data and tools using MCP.

The problem we focused on is caregiver coordination. A caregiver often needs to schedule appointments, prepare reminders, keep doctor questions, notify family members, and retain a history of what happened. These tasks are fragmented across calendars, notes, messages, and personal memory.

CareFlow AI turns one natural-language request into an approved, auditable workflow across those tools.

## Demo Setup

I will use this request:

```text
Schedule mom cardiology follow-up on 2026-05-12 09:00, remind me to bring insurance card, save note ask about dizziness and medication side effects, and notify me on Telegram.
```

First, I seed the demo data. This gives the system a caregiver user and two dependents, mom and dad, with structured care context.

## MCP Tool Discovery

Before running the workflow, the application exposes its tools through an MCP-style registry.

The available tools are:

- `patient.get_context`
- `calendar.create_event`
- `tasks.create_task`
- `notes.save_note`
- `telegram.send_message`
- `workflow.get_history`
- `audit.list_actions`

Each tool includes a description, input schema, output schema, provider, and whether user approval is required.

This is important because the agent does not directly hardcode external systems. It selects and invokes schema-defined tools through a common interface.

## Planning And Human Approval

Next, I click **Plan workflow**.

The coordinator agent parses the caregiver request and prepares a set of MCP tool calls. It plans to retrieve patient context, create a calendar event, create a reminder task, save the doctor question note, and send a Telegram notification.

Because some tools affect real-world systems, the UI shows the plan before execution. The caregiver can review the tool calls and then click **Approve & Run**.

## Execution

After approval, the coordinator agent executes the workflow.

First, it calls `patient.get_context` to retrieve mom's care context. Then it delegates scheduling to the scheduler agent, which calls `calendar.create_event`. If Google Calendar credentials are configured, this creates a real Google Calendar event. If not, the system falls back to the demo calendar store while still recording the provider status.

The task agent calls `tasks.create_task` to create the preparation reminder. The notes agent calls `notes.save_note` to persist doctor questions. Finally, the notification agent calls `telegram.send_message`. With Telegram credentials configured, the caregiver receives a real Telegram message. Without credentials, the attempt is stored in the audit log as a fallback.

## Auditability

The console shows the complete agent timeline and every MCP tool call with inputs, outputs, provider status, and success or fallback state.

The workflow is stored in persistent history, and the audit log can be queried independently. This gives us traceability across agents, tools, and data.

## Why This Fits Track 2

CareFlow AI demonstrates the Track 2 goal directly:

- A primary agent coordinates specialist sub-agents.
- Tools are exposed through an MCP-style registry.
- The system uses real external tools like Google Calendar and Telegram.
- Structured care data and workflow history are persisted.
- Multi-step workflows are planned, approved, executed, and audited.
- The whole system is deployed as an API-based application on Cloud Run.

## Closing

The key idea is that CareFlow AI separates agent reasoning from tool execution. MCP gives the coordinator a safe, inspectable way to use real-world tools, while the caregiver keeps visibility and control over what actions are taken.

