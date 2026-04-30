#!/usr/bin/env bash
set -euo pipefail
PROJECT_ID="${1:-}"
REGION="${REGION:-asia-southeast1}"
SERVICE_NAME="${SERVICE_NAME:-careflow-ai}"
REPO_NAME="${REPO_NAME:-careflow-ai-repo}"
IMAGE_NAME="${IMAGE_NAME:-careflow-ai}"
if [[ -z "$PROJECT_ID" ]]; then echo "Usage: bash scripts/deploy.sh YOUR_GCP_PROJECT_ID"; exit 1; fi
command -v gcloud >/dev/null 2>&1 || { echo "gcloud CLI is required."; exit 1; }
gcloud config set project "$PROJECT_ID"
gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com secretmanager.googleapis.com
if ! gcloud artifacts repositories describe "$REPO_NAME" --location="$REGION" >/dev/null 2>&1; then
  gcloud artifacts repositories create "$REPO_NAME" --repository-format=docker --location="$REGION" --description="Docker repo for CareFlow AI"
fi
IMAGE_URI="$REGION-docker.pkg.dev/$PROJECT_ID/$REPO_NAME/$IMAGE_NAME:latest"
gcloud builds submit --tag "$IMAGE_URI" .
ENV_VARS="ENV=prod"
ENV_VARS="$ENV_VARS,GOOGLE_CALENDAR_ENABLED=${GOOGLE_CALENDAR_ENABLED:-false}"
ENV_VARS="$ENV_VARS,GOOGLE_CALENDAR_ID=${GOOGLE_CALENDAR_ID:-primary}"
ENV_VARS="$ENV_VARS,TELEGRAM_ENABLED=${TELEGRAM_ENABLED:-false}"
if [[ -n "${TELEGRAM_BOT_TOKEN:-}" ]]; then ENV_VARS="$ENV_VARS,TELEGRAM_BOT_TOKEN=$TELEGRAM_BOT_TOKEN"; fi
if [[ -n "${TELEGRAM_CHAT_ID:-}" ]]; then ENV_VARS="$ENV_VARS,TELEGRAM_CHAT_ID=$TELEGRAM_CHAT_ID"; fi
DEPLOY_ARGS=(
  run deploy "$SERVICE_NAME"
  --image "$IMAGE_URI"
  --region "$REGION"
  --platform managed
  --allow-unauthenticated
  --memory 512Mi
  --cpu 1
  --max-instances 2
)
if [[ -n "${GOOGLE_CALENDAR_SECRET_NAME:-}" ]]; then
  GOOGLE_CALENDAR_SECRET_FILE="${GOOGLE_CALENDAR_SECRET_FILE:-/secrets/google-calendar/key.json}"
  ENV_VARS="$ENV_VARS,GOOGLE_CALENDAR_CREDENTIALS_FILE=$GOOGLE_CALENDAR_SECRET_FILE"
  DEPLOY_ARGS+=(--update-secrets "$GOOGLE_CALENDAR_SECRET_FILE=$GOOGLE_CALENDAR_SECRET_NAME:latest")
elif [[ -n "${GOOGLE_CALENDAR_CREDENTIALS_FILE:-}" ]]; then
  ENV_VARS="$ENV_VARS,GOOGLE_CALENDAR_CREDENTIALS_FILE=$GOOGLE_CALENDAR_CREDENTIALS_FILE"
fi
gcloud "${DEPLOY_ARGS[@]}" --set-env-vars "$ENV_VARS"
SERVICE_URL=$(gcloud run services describe "$SERVICE_NAME" --region "$REGION" --format='value(status.url)')
echo "Open: $SERVICE_URL"
echo "Swagger: $SERVICE_URL/docs"
echo "Seed demo: curl -X POST $SERVICE_URL/seed-demo"
echo "MCP tools: $SERVICE_URL/api/v1/mcp/tools"
