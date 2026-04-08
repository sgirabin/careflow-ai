param([Parameter(Mandatory=$true)][string]$ProjectId,[string]$Region="asia-southeast1",[string]$ServiceName="careflow-ai",[string]$RepoName="careflow-ai-repo",[string]$ImageName="careflow-ai")
$ErrorActionPreference="Stop"
if (-not (Get-Command gcloud -ErrorAction SilentlyContinue)) { throw "gcloud CLI is required." }
gcloud config set project $ProjectId | Out-Null
gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com | Out-Null
$repoExists=$true
try { gcloud artifacts repositories describe $RepoName --location=$Region | Out-Null } catch { $repoExists=$false }
if (-not $repoExists) { gcloud artifacts repositories create $RepoName --repository-format=docker --location=$Region --description="Docker repo for CareFlow AI" | Out-Null }
$ImageUri="$Region-docker.pkg.dev/$ProjectId/$RepoName/$ImageName`:latest"
gcloud builds submit --tag $ImageUri .
gcloud run deploy $ServiceName --image $ImageUri --region $Region --platform managed --allow-unauthenticated --memory 512Mi --cpu 1 --max-instances 2 --set-env-vars "ENV=prod"
$ServiceUrl = gcloud run services describe $ServiceName --region $Region --format="value(status.url)"
Write-Host "Open: $ServiceUrl"
Write-Host "Swagger: $ServiceUrl/docs"
Write-Host "Seed demo: curl -X POST $ServiceUrl/seed-demo"
