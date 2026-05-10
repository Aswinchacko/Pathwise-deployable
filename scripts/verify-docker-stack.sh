#!/usr/bin/env bash
# PathWise: bring stack up and probe HTTP health via nginx (:80) + exposed microlearning (:8008).
# Usage (repo root): bash scripts/verify-docker-stack.sh
# Env: BASE=http://127.0.0.1   WAIT_SECS=90   COMPOSE_FILE=docker-compose.yml

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

COMPOSE_FILE="${COMPOSE_FILE:-docker-compose.yml}"
BASE="${BASE:-http://127.0.0.1}"
WAIT_SECS="${WAIT_SECS:-90}"

if ! command -v docker >/dev/null 2>&1; then
  echo "ERROR: docker not found. Install Docker Desktop / Engine and ensure it is on PATH."
  exit 1
fi

if [[ ! -f .env ]]; then
  echo "WARN: no .env in repo root — copy env.template to .env and set secrets before production."
fi

echo "=== docker compose -f $COMPOSE_FILE up -d --build ==="
docker compose -f "$COMPOSE_FILE" up -d --build

echo "=== waiting up to ${WAIT_SECS}s for nginx ($BASE/health) ==="
deadline=$((SECONDS + WAIT_SECS))
while (( SECONDS < deadline )); do
  code="$(curl -s -o /dev/null -w "%{http_code}" "$BASE/health" 2>/dev/null || echo 000)"
  if [[ "$code" == "200" ]]; then
    echo "nginx gateway responded ($code)"
    break
  fi
  sleep 2
done

if [[ "$(curl -s -o /dev/null -w "%{http_code}" "$BASE/health" 2>/dev/null || echo 000)" != "200" ]]; then
  echo "ERROR: nginx did not become healthy at $BASE/health — run: docker compose -f $COMPOSE_FILE ps && docker compose -f $COMPOSE_FILE logs --tail=80 nginx"
  exit 1
fi

probe() {
  local url="$1"
  local name="$2"
  local code
  code="$(curl -s -o /dev/null -w "%{http_code}" "$url" 2>/dev/null || echo 000)"
  if [[ "$code" =~ ^2 ]]; then
    echo "OK  $name  ($code)  $url"
  else
    echo "FAIL $name  ($code)  $url"
    return 1
  fi
}

fail=0
echo "=== probing services through nginx ==="
probe "$BASE/health" "nginx" || fail=1
probe "$BASE/api/health" "auth" || fail=1
probe "$BASE/api/roadmap/health" "roadmap" || fail=1
probe "$BASE/api/chatbot/health" "chatbot" || fail=1
probe "$BASE/api/jobs/health" "jobs" || fail=1
probe "$BASE/api/mentors/health" "mentors" || fail=1
probe "$BASE/api/projects/health" "projects" || fail=1
probe "$BASE/api/resume/health" "resume" || fail=1
probe "$BASE/api/subscription/health" "subscription" || fail=1
probe "$BASE/api/resources/health" "resources" || fail=1
probe "$BASE/api/microlearning/health" "microlearning-via-nginx" || fail=1

echo "=== microlearning direct port (compose publishes 8008) ==="
code="$(curl -s -o /dev/null -w "%{http_code}" "http://127.0.0.1:8008/health" 2>/dev/null || echo 000)"
if [[ "$code" =~ ^2 ]]; then
  echo "OK  microlearning-container  ($code)  http://127.0.0.1:8008/health"
else
  echo "FAIL microlearning-container  ($code)  http://127.0.0.1:8008/health"
  fail=1
fi

if [[ "$fail" -ne 0 ]]; then
  echo ""
  echo "Some probes failed. Inspect: docker compose -f $COMPOSE_FILE ps"
  echo "Logs: docker compose -f $COMPOSE_FILE logs --tail=100 <service>"
  exit 1
fi

echo ""
echo "All probes passed. Safe to push / deploy (still set real secrets in .env on AWS)."
