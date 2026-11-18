#!/usr/bin/env bash
# Write the secret files a developer machine or a CI run needs, outside version control.
# Each value is generated once per machine and kept; production values live on the host only.
if [ -z "${BASH_VERSION:-}" ]; then exec bash "$0" "$@"; fi
set -euo pipefail
cd "$(dirname "$0")/.."

dir="${PORTAL_SECRETS_DIR:-./.secrets}"
mkdir -p "$dir"

write_once() {
  local file="$dir/$1" value="$2"
  if [ ! -s "$file" ]; then
    printf '%s' "$value" > "$file"
  fi
  # Development values only: readable by the unprivileged users of the containers that mount them.
  chmod 644 "$file"
}

random() { od -An -N24 -tx1 /dev/urandom | tr -d ' \n'; }

write_once db_password "$(random)"
write_once keycloak_db_password "$(random)"
write_once keycloak_admin_password "$(random)"
