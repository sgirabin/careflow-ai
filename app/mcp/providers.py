from __future__ import annotations

import datetime as dt
import re
from typing import Any

import requests
from sqlalchemy.orm import Session

from app.config import (
    GOOGLE_CALENDAR_CREDENTIALS_FILE,
    GOOGLE_CALENDAR_ENABLED,
    GOOGLE_CALENDAR_ID,
    GOOGLE_CALENDAR_TOKEN_FILE,
    TELEGRAM_BOT_TOKEN,
    TELEGRAM_CHAT_ID,
    TELEGRAM_ENABLED,
)
from app.models import Dependent
from app.tools.calendar_tool import create_calendar_event
from app.tools.db_tool import list_workflow_history
from app.tools.notes_tool import save_note
from app.tools.task_tool import create_task


def _provider_status(provider: str, mode: str, fallback_reason: str | None = None) -> dict[str, Any]:
    return {"provider": provider, "mode": mode, "fallback_reason": fallback_reason}


def _safe_error(exc: Exception) -> str:
    text = str(exc)
    if TELEGRAM_BOT_TOKEN:
        text = text.replace(TELEGRAM_BOT_TOKEN, "[redacted-token]")
    text = re.sub(r"/bot[^/]+/", "/bot[redacted]/", text)
    return text[:240]


def get_patient_context(db: Session, user_id: int, dependent_name: str) -> dict[str, Any]:
    dependent = (
        db.query(Dependent)
        .filter(Dependent.user_id == user_id, Dependent.name.ilike(dependent_name))
        .first()
    )
    if not dependent:
        raise ValueError(f"Dependent '{dependent_name}' not found")
    context = dependent.medical_context or ""
    risk_flags = []
    if "dizziness" in context.lower() or dependent.name.lower() == "mom":
        risk_flags.append("dizziness")
    conditions = []
    lower = context.lower()
    if "hypertension" in lower:
        conditions.append("hypertension")
    if "diabetes" in lower:
        conditions.append("diabetes")
    return {
        "dependent_id": dependent.id,
        "dependent": dependent.name,
        "relation": dependent.relation,
        "medical_context": context,
        "conditions": conditions,
        "care_preferences": ["morning appointments"],
        "risk_flags": risk_flags,
    }


def create_calendar_event_provider(
    db: Session,
    dependent_id: int,
    title: str,
    start_time: str,
    end_time: str | None = None,
) -> dict[str, Any]:
    local_result = create_calendar_event(db, dependent_id, title, start_time, end_time)
    if not GOOGLE_CALENDAR_ENABLED:
        return {
            **local_result,
            "external_provider": _provider_status("sqlite_calendar", "fallback", "GOOGLE_CALENDAR_ENABLED is false"),
        }
    if not GOOGLE_CALENDAR_CREDENTIALS_FILE:
        return {
            **local_result,
            "external_provider": _provider_status("sqlite_calendar", "fallback", "Google credentials file is not configured"),
        }
    try:
        import json
        from pathlib import Path

        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google.oauth2 import service_account
        from googleapiclient.discovery import build

        scopes = ["https://www.googleapis.com/auth/calendar.events"]
        credential_path = Path(GOOGLE_CALENDAR_CREDENTIALS_FILE)
        credential_info = json.loads(credential_path.read_text())
        if credential_info.get("type") == "service_account":
            credentials = service_account.Credentials.from_service_account_file(
                GOOGLE_CALENDAR_CREDENTIALS_FILE,
                scopes=scopes,
            )
        elif "web" in credential_info or "installed" in credential_info:
            token_path = Path(GOOGLE_CALENDAR_TOKEN_FILE)
            if not token_path.exists():
                return {
                    **local_result,
                    "external_provider": _provider_status(
                        "sqlite_calendar",
                        "fallback",
                        f"OAuth client credentials need a token file. Run: python scripts/google_calendar_auth.py. Expected token file: {GOOGLE_CALENDAR_TOKEN_FILE}",
                    ),
                }
            credentials = Credentials.from_authorized_user_file(str(token_path), scopes)
            if credentials.expired and credentials.refresh_token:
                credentials.refresh(Request())
                token_path.write_text(credentials.to_json())
        elif credential_info.get("type") == "authorized_user":
            credentials = Credentials.from_authorized_user_file(GOOGLE_CALENDAR_CREDENTIALS_FILE, scopes)
            if credentials.expired and credentials.refresh_token:
                credentials.refresh(Request())
        else:
            return {
                **local_result,
                "external_provider": _provider_status("sqlite_calendar", "fallback", "Unsupported Google credential JSON type"),
            }
        service = build("calendar", "v3", credentials=credentials, cache_discovery=False)
        start_dt = dt.datetime.fromisoformat(start_time.replace("Z", "+00:00"))
        if end_time:
            end_dt = dt.datetime.fromisoformat(end_time.replace("Z", "+00:00"))
        else:
            end_dt = start_dt + dt.timedelta(hours=1)
        event = {
            "summary": title,
            "description": f"Created by CareFlow AI for dependent #{dependent_id}",
            "start": {"dateTime": start_dt.isoformat(), "timeZone": "Asia/Singapore"},
            "end": {"dateTime": end_dt.isoformat(), "timeZone": "Asia/Singapore"},
        }
        created = service.events().insert(calendarId=GOOGLE_CALENDAR_ID, body=event).execute()
        return {
            **local_result,
            "external_ref": created.get("id") or local_result["external_ref"],
            "html_link": created.get("htmlLink"),
            "external_provider": _provider_status("google_calendar", "live"),
        }
    except Exception as exc:
        return {
            **local_result,
            "external_provider": _provider_status("sqlite_calendar", "fallback", _safe_error(exc)),
        }


def create_task_provider(db: Session, dependent_id: int | None, title: str, due_time: str | None = None) -> dict[str, Any]:
    return {
        **create_task(db, dependent_id, title, due_time),
        "external_provider": _provider_status("sqlite_tasks", "demo"),
    }


def save_note_provider(db: Session, dependent_id: int | None, title: str, content: str) -> dict[str, Any]:
    return {
        **save_note(db, dependent_id, title, content),
        "external_provider": _provider_status("sqlite_notes", "demo"),
    }


def send_telegram_message(text: str, chat_id: str | None = None) -> dict[str, Any]:
    target_chat_id = chat_id or TELEGRAM_CHAT_ID
    if not TELEGRAM_ENABLED:
        return {
            "status": "fallback",
            "message_preview": text[:160],
            "external_provider": _provider_status("audit_log", "fallback", "TELEGRAM_ENABLED is false"),
        }
    if not TELEGRAM_BOT_TOKEN or not target_chat_id:
        return {
            "status": "fallback",
            "message_preview": text[:160],
            "external_provider": _provider_status("audit_log", "fallback", "Telegram token or chat ID is missing"),
        }
    try:
        response = requests.post(
            f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
            json={"chat_id": target_chat_id, "text": text},
            timeout=10,
        )
        payload = response.json()
        if not response.ok or not payload.get("ok"):
            return {
                "status": "failed",
                "telegram_response": payload,
                "external_provider": _provider_status("telegram", "failed", response.text[:240]),
            }
        return {
            "status": "sent",
            "message_id": payload.get("result", {}).get("message_id"),
            "chat_id": target_chat_id,
            "external_provider": _provider_status("telegram", "live"),
        }
    except Exception as exc:
        return {
            "status": "fallback",
            "message_preview": text[:160],
            "external_provider": _provider_status("audit_log", "fallback", _safe_error(exc)),
        }


def get_workflow_history_provider(db: Session, user_id: int, limit: int = 20) -> dict[str, Any]:
    rows = list_workflow_history(db, user_id, limit)
    return {
        "user_id": user_id,
        "count": len(rows),
        "items": [
            {
                "workflow_id": row.workflow_id,
                "summary": row.summary,
                "prompt": row.prompt,
                "dependent_name": row.dependent_name,
                "status": row.status,
                "created_at": row.created_at.isoformat() if row.created_at else None,
            }
            for row in rows
        ],
    }
