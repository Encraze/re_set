#!/usr/bin/env bash
# Build the portal, start it under docker compose, probe it through the reverse proxy and tear it
# down. Runs under COMPOSE_PROJECT_NAME when set, and its own project name otherwise, so it never
# touches a developer's running stack.
if [ -z "${BASH_VERSION:-}" ]; then exec bash "$0" "$@"; fi
set -euo pipefail
cd "$(dirname "$0")/.."
export COMPOSE_PROJECT_NAME="${COMPOSE_PROJECT_NAME:-portal-smoke}"

bash scripts/local-secrets.sh

teardown() { docker compose down --volumes --remove-orphans >/dev/null 2>&1 || true; }
trap teardown EXIT

docker compose build
if ! docker compose up --detach --wait --wait-timeout 300; then
  docker compose ps
  docker compose logs --tail 40
  exit 1
fi

echo "smoke: GET http://localhost/api/health"
curl --fail --silent --show-error --max-time 10 http://localhost/api/health
echo
echo "smoke: GET http://localhost/"
curl --fail --silent --show-error --max-time 10 http://localhost/ | grep -q '<div id="app"></div>'

echo "smoke: green"
