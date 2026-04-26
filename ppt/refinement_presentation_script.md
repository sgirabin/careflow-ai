# CareFlow AI Refinement Presentation Script

Use this script for the April 29 video recording.

CareFlow AI is our Track 2 submission for connecting AI agents to real-world data and tools using MCP.

The problem is caregiver coordination. A caregiver may need to schedule an appointment, prepare reminders, keep doctor questions, notify family members, and retain history. Those actions usually live across separate tools.

CareFlow AI turns one natural-language request into a planned, approved, auditable workflow.

For the demo, I will use this request:

```text
Schedule mom cardiology follow-up on 2026-05-12 09:00, remind me to bring insurance card, save note ask about dizziness and medication side effects, and notify me on Telegram.
```

First, I seed the demo data. Then I show the MCP tool registry. The system exposes schema-defined tools for patient context, calendar events, tasks, notes, Telegram notifications, workflow history, and audit logs.

Next, I click Plan workflow. The coordinator agent parses the request and prepares the MCP tool calls. Since some actions affect real-world tools, the UI asks for human approval before execution.

After approval, the coordinator retrieves patient context, delegates scheduling to the scheduler agent, creates the reminder through the task tool, saves doctor questions through the notes tool, and sends the workflow summary through Telegram. If Google Calendar or Telegram credentials are configured, those calls go to the real external services. If not, the system uses safe fallbacks while still recording provider status.

The console then shows the full agent timeline, every MCP tool call, inputs, outputs, created records, workflow history, and audit log.

This fits Track 2 because CareFlow AI has a primary agent coordinating specialist agents, connects to real-world tools through an MCP-style registry, persists structured data, handles a multi-step workflow, and is deployed as an API-based system on Cloud Run.

The key idea is that MCP separates agent reasoning from tool execution. The caregiver keeps visibility and approval, while the system safely coordinates tools and records every action.

