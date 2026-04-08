import os
APP_NAME=os.getenv('APP_NAME','CareFlow AI')
APP_VERSION=os.getenv('APP_VERSION','1.0.0')
ENV=os.getenv('ENV','dev')
DATABASE_URL=os.getenv('DATABASE_URL','sqlite:///./careflowai.db')
