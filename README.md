# CareFlow AI

MCP-native multi-agent care coordination assistant for GenAI Academy APAC Track 2.

## About

CareFlow AI turns one caregiver request into an approved, auditable workflow across patient context, scheduling, reminders, notes, notifications, and history. The coordinator agent uses an MCP-style tool registry so every real-world capability is discoverable by schema, callable through a standard interface, and persisted in an audit log.

## Track 2 Highlights

- Primary coordinator agent plus specialist scheduler, task, notes, and notification agents
- MCP-style tool discovery at `/api/v1/mcp/tools`
- MCP-style tool execution at `/api/v1/mcp/tools/call`
- Real Google Calendar integration when configured, with SQLite fallback
- Real Telegram Bot API notification when configured, with audit fallback
- Structured patient context and persistent workflow history
- Human approval flow in the demo console
- Full agent/tool trace for presentation and judging

## Demo Flow

1. Open `/`
2. Click **Seed demo**
3. Click **Plan workflow**
4. Review planned MCP tool calls
5. Click **Approve & Run**
6. Show the agent timeline, external provider status, created records, history, and audit log

Demo prompt:

```text
Schedule mom cardiology follow-up on 2026-05-12 09:00, remind me to bring insurance card, save note ask about dizziness and medication side effects, and notify me on Telegram
```

## API

- Demo console: `/`
- Swagger docs: `/docs`
- Health: `/health`
- Seed demo data: `POST /seed-demo`
- Plan workflow: `POST /api/v1/workflows/plan`
- Run approved workflow: `POST /api/v1/workflows/run`
- Workflow history: `GET /api/v1/history/{user_id}`
- MCP tools: `GET /api/v1/mcp/tools`
- MCP tool call: `POST /api/v1/mcp/tools/call`
- Audit log: `GET /api/v1/audit`

## MCP Tools

```text
patient.get_context
calendar.create_event
tasks.create_task
notes.save_note
telegram.send_message
workflow.get_history
audit.list_actions
```

## Local Run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000`.

## External Tool Configuration

The app works without external credentials. In that mode, Calendar and Telegram use safe fallbacks and still write audit logs.

Telegram:

```bash
export TELEGRAM_ENABLED=true
export TELEGRAM_BOT_TOKEN="your-bot-token"
export TELEGRAM_CHAT_ID="your-chat-id"
```

Google Calendar with a service account:

```bash
export GOOGLE_CALENDAR_ENABLED=true
export GOOGLE_CALENDAR_ID="primary"
export GOOGLE_CALENDAR_CREDENTIALS_FILE="/path/to/service-account.json"
```

For a shared calendar, grant the service account write access to the calendar and set `GOOGLE_CALENDAR_ID` to that calendar ID.

Google Calendar with an OAuth client JSON:

```bash
export GOOGLE_CALENDAR_ENABLED=true
export GOOGLE_CALENDAR_ID="your-calendar-id"
export GOOGLE_CALENDAR_CREDENTIALS_FILE="/path/to/oauth-client.json"
export GOOGLE_CALENDAR_TOKEN_FILE="./google-calendar-token.json"
python scripts/google_calendar_auth.py
```

The auth script opens a browser once and writes an authorized-user token file. Keep that token file private.

## Deploy

```bash
bash scripts/deploy.sh YOUR_GCP_PROJECT_ID
```

Optional live tool deployment:

```bash
export TELEGRAM_ENABLED=true
export TELEGRAM_BOT_TOKEN="your-bot-token"
export TELEGRAM_CHAT_ID="your-chat-id"
export GOOGLE_CALENDAR_ENABLED=true
export GOOGLE_CALENDAR_ID="your-shared-calendar-id"
bash scripts/deploy.sh YOUR_GCP_PROJECT_ID
```

For Google Calendar on Cloud Run, store the service-account JSON in Secret Manager and mount it during deploy:

```bash
gcloud secrets create careflow-google-calendar-key \
  --data-file="/path/to/service-account.json"

export GOOGLE_CALENDAR_ENABLED=true
export GOOGLE_CALENDAR_ID="your-shared-calendar-id"
export GOOGLE_CALENDAR_SECRET_NAME="careflow-google-calendar-key"
export GOOGLE_CALENDAR_SECRET_FILE="/secrets/google-calendar/key.json"

bash scripts/deploy.sh YOUR_GCP_PROJECT_ID
```

For Telegram on Cloud Run:

```bash
export TELEGRAM_ENABLED=true
export TELEGRAM_BOT_TOKEN="your-bot-token"
export TELEGRAM_CHAT_ID="your-chat-id"
```

Do not commit `.env`, Google credential JSON files, or generated token files.

## Architecture

```text
User Request
   ↓
CareFlow Demo Console
   ↓
CoordinatorAgent
   ↓
MCP Tool Registry
   ↓
patient.get_context
calendar.create_event -> Google Calendar / SQLite fallback
tasks.create_task     -> SQLite task manager
notes.save_note       -> SQLite notes
telegram.send_message -> Telegram Bot API / audit fallback
audit.list_actions    -> SQLite audit log
   ↓
Workflow History + Agent Tool Trace
```
