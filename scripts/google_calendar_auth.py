from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from google_auth_oauthlib.flow import InstalledAppFlow


SCOPES = ["https://www.googleapis.com/auth/calendar.events"]


def main() -> None:
    load_dotenv()
    credentials_file = os.getenv("GOOGLE_CALENDAR_CREDENTIALS_FILE")
    token_file = os.getenv("GOOGLE_CALENDAR_TOKEN_FILE", "./google-calendar-token.json")
    if not credentials_file:
        raise SystemExit("GOOGLE_CALENDAR_CREDENTIALS_FILE is not set")
    if not Path(credentials_file).exists():
        raise SystemExit(f"Credential file does not exist: {credentials_file}")
    flow = InstalledAppFlow.from_client_secrets_file(credentials_file, SCOPES)
    credentials = flow.run_local_server(port=0)
    Path(token_file).write_text(credentials.to_json())
    print(f"Saved Google Calendar OAuth token to {token_file}")


if __name__ == "__main__":
    main()

