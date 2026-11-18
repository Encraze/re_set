#!/usr/bin/env bash
# Run an Alembic command against the compose stack's database, starting the database first.
#   sh scripts/migrate.sh upgrade head     apply every migration
#   sh scripts/migrate.sh downgrade -1     revert the latest one
# The database keeps running afterwards; `docker compose down` stops it.
if [ -z "${BASH_VERSION:-}" ]; then exec bash "$0" "$@"; fi
set -euo pipefail
cd "$(dirname "$0")/.."

bash scripts/local-secrets.sh
docker compose up --detach --wait --wait-timeout 120 db >/dev/null
uv run alembic "$@"
