# CareFlow AI Refinement Slide Updates

## Problem

Caregivers coordinate health tasks across fragmented tools: calendars, reminders, notes, messaging, and history. Important appointment preparation details are easy to lose.

## Solution

CareFlow AI is an MCP-native care coordination assistant. It turns one caregiver request into a planned, approved, and auditable workflow across real-world tools.

## Architecture

```text
User Request
  -> Demo Console
  -> CoordinatorAgent
  -> MCP Tool Registry
  -> patient.get_context
  -> calendar.create_event
  -> tasks.create_task
  -> notes.save_note
  -> telegram.send_message
  -> workflow history + audit log
```

## MCP Tools

- `patient.get_context`
- `calendar.create_event`
- `tasks.create_task`
- `notes.save_note`
- `telegram.send_message`
- `workflow.get_history`
- `audit.list_actions`

## Demo Script On Slide

```text
Schedule mom cardiology follow-up on 2026-05-12 09:00,
remind me to bring insurance card,
save note ask about dizziness and medication side effects,
and notify me on Telegram.
```

## Track 2 Fit

- Multi-agent coordination
- MCP-style schema-based tool discovery and invocation
- Real external tools: Google Calendar and Telegram
- Persistent workflow history and audit log
- Human approval before real-world actions
- API deployment on Cloud Run

## Closing

CareFlow AI connects agent reasoning to real-world tools while keeping every action visible, approved, and auditable.

