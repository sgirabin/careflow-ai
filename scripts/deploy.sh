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
gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com
if ! gcloud artifacts repositories describe "$REPO_NAME" --location="$REGION" >/dev/null 2>&1; then
  gcloud artifacts repositories create "$REPO_NAME" --repository-format=docker --location="$REGION" --description="Docker repo for CareFlow AI"
fi
IMAGE_URI="$REGION-docker.pkg.dev/$PROJECT_ID/$REPO_NAME/$IMAGE_NAME:latest"
gcloud builds submit --tag "$IMAGE_URI" .
gcloud run deploy "$SERVICE_NAME" --image "$IMAGE_URI" --region "$REGION" --platform managed --allow-unauthenticated --memory 512Mi --cpu 1 --max-instances 2 --set-env-vars "ENV=prod"
SERVICE_URL=$(gcloud run services describe "$SERVICE_NAME" --region "$REGION" --format='value(status.url)')
echo "Open: $SERVICE_URL"
echo "Swagger: $SERVICE_URL/docs"
echo "Seed demo: curl -X POST $SERVICE_URL/seed-demo"
