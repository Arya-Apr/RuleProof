#!/usr/bin/env bash
# Start the whole app the way a visitor would and check that it really works.
# Uses its own project name and ports, so it never touches a running copy or its data.
set -euo pipefail
cd "$(dirname "$0")/.."

export COMPOSE_PROJECT_NAME=ruleproof-smoke WEB_PORT=3999 API_PORT=8999
cleanup() { docker compose down --volumes --timeout 2 >/dev/null 2>&1; }
trap 'status=$?; [ $status -eq 0 ] || docker compose logs --tail 40; cleanup; exit $status' EXIT

docker compose up --build --detach --wait --wait-timeout 90

echo "Checking the backend and database"
curl -fsS "http://127.0.0.1:$API_PORT/api/health" | grep -q '"database":true'

echo "Checking the web page"
[ "$(curl -fsS "http://127.0.0.1:$WEB_PORT/" | grep -o '✓ Working' | wc -l)" -ge 2 ]

echo "Checking that the page reports a stopped database"
docker compose stop --timeout 2 db
curl -fsS "http://127.0.0.1:$WEB_PORT/" | grep -q '✗ Not reachable'

echo "Smoke test passed"
