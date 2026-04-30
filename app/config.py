import os
from dotenv import load_dotenv

load_dotenv()

APP_NAME=os.getenv('APP_NAME','CareFlow AI')
APP_VERSION=os.getenv('APP_VERSION','1.0.0')
ENV=os.getenv('ENV','dev')
DATABASE_URL=os.getenv('DATABASE_URL','sqlite:///./careflowai.db')
GOOGLE_CALENDAR_ENABLED=os.getenv('GOOGLE_CALENDAR_ENABLED','false').lower()=='true'
GOOGLE_CALENDAR_ID=os.getenv('GOOGLE_CALENDAR_ID','primary')
GOOGLE_CALENDAR_CREDENTIALS_FILE=os.getenv('GOOGLE_CALENDAR_CREDENTIALS_FILE') or os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
GOOGLE_CALENDAR_TOKEN_FILE=os.getenv('GOOGLE_CALENDAR_TOKEN_FILE','./google-calendar-token.json')
TELEGRAM_ENABLED=os.getenv('TELEGRAM_ENABLED','false').lower()=='true'
TELEGRAM_BOT_TOKEN=os.getenv('TELEGRAM_BOT_TOKEN','')
TELEGRAM_CHAT_ID=os.getenv('TELEGRAM_CHAT_ID','')
