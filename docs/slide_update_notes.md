# Slide Update Notes

Use these edits to refresh the existing PDF/PPT narrative for the refinement video.

## Slide: Problem

Caregivers coordinate care across fragmented tools: calendars, reminders, notes, messages, and patient history. Missing one step can lead to poor preparation, missed appointments, or lost doctor questions.

## Slide: Solution

CareFlow AI is an MCP-native care coordination assistant. A coordinator agent turns one caregiver request into a planned workflow, asks for approval, invokes real-world tools, and stores a complete audit trail.

## Slide: Architecture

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

## Slide: MCP Tools

- `patient.get_context`: structured care context
- `calendar.create_event`: Google Calendar with SQLite fallback
- `tasks.create_task`: caregiver preparation task
- `notes.save_note`: doctor questions and care notes
- `telegram.send_message`: real caregiver notification
- `audit.list_actions`: tool-call audit history

## Slide: Demo

Prompt:

```text
Schedule mom cardiology follow-up on 2026-05-12 09:00, remind me to bring insurance card, save note ask about dizziness and medication side effects, and notify me on Telegram.
```

Show:

1. Seed demo data
2. MCP tools list
3. Plan workflow
4. Approve and run
5. Agent timeline
6. Telegram/provider status
7. History and audit log

## Slide: Track 2 Fit

- Multi-agent coordination
- MCP-style schema-based tool registry
- Real-world tools: Google Calendar and Telegram
- Persistent database state
- Human approval for real-world actions
- API-based deployment on Cloud Run

## Slide: Impact

CareFlow AI reduces the coordination burden for caregivers by connecting agent reasoning to real tools while keeping every action inspectable, approved, and auditable.

