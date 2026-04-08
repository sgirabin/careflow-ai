#!/usr/bin/env bash
set -euo pipefail
BASE_URL="${1:-http://127.0.0.1:8000}"
curl -s -X POST "$BASE_URL/seed-demo" | python3 -m json.tool
curl -s -X POST "$BASE_URL/api/v1/workflows/run" -H "Content-Type: application/json" -d '{"user_id":1,"prompt":"Schedule mom cardiology follow-up on 2026-04-12 09:00, remind me to bring insurance card, save note ask about dizziness and medication side effects"}' | python3 -m json.tool
curl -s "$BASE_URL/api/v1/history/1" | python3 -m json.tool
