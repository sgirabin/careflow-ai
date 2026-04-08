# CareFlow AI

Hackathon-ready multi-agent care coordination workflow assistant.

## Why this project is strong
CareFlow AI turns one natural-language request into a coordinated workflow across scheduling, reminders, notes, and persistent history. It is intentionally narrow enough to demo reliably, but broad enough to prove multi-agent orchestration, tool use, database state, and API deployment.

## What is included
- Demo UI at `/`
- Swagger docs at `/docs`
- Health endpoint at `/health`
- Demo seeding endpoint at `/seed-demo`
- Workflow execution endpoint at `/api/v1/workflows/run`
- Workflow history endpoint at `/api/v1/history/{user_id}`

## Local run
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open `/`, `/docs`, and `/api/v1/history/1`.

## Demo flow
1. Open `/`
2. Click **Seed now**
3. Run this prompt:
   
   `Schedule mom cardiology follow-up on 2026-04-12 09:00, remind me to bring insurance card, save note ask about dizziness and medication side effects`
4. Show the JSON response and workflow history.

## Deploy
```bash
bash scripts/deploy.sh YOUR_GCP_PROJECT_ID
```

Or on Windows PowerShell:
```powershell
./scripts/deploy.ps1 -ProjectId YOUR_GCP_PROJECT_ID
```

## Architecture summary
- **CoordinatorAgent**: primary orchestrator
- **SchedulerAgent**: creates appointment actions
- **TaskAgent**: creates reminder tasks
- **NotesAgent**: stores notes / doctor questions
- **Tool layer**: calendar/task/notes/database tools, structured to map cleanly to MCP-style tool interfaces
- **Database**: SQLite for demo speed; AlloyDB AI / PostgreSQL in production
- **Deployment**: Cloud Run + Artifact Registry
