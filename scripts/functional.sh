#!/usr/bin/env bash
# Run the functional tests in Chromium, through Playwright, against the whole stack under docker
# compose, then tear the stack down.
#   sh scripts/functional.sh                        the whole functional tree
#   sh scripts/functional.sh AC_0001_1 AC_0002_3    only the tests of those criteria
# A test names the criterion it verifies in its function name, lower-cased: test_ac_0001_1_<what>.
# Results land as JUnit XML in test-results/functional.xml. Runs under COMPOSE_PROJECT_NAME when
# set, and its own project name otherwise, so it never touches a developer's running stack.
if [ -z "${BASH_VERSION:-}" ]; then exec bash "$0" "$@"; fi
set -euo pipefail
cd "$(dirname "$0")/.."
export COMPOSE_PROJECT_NAME="${COMPOSE_PROJECT_NAME:-portal-functional}"

selection=()
if [ "$#" -gt 0 ]; then
  expr=""
  for id in "$@"; do
    if ! [[ "$id" =~ ^AC_[0-9]{4}_[0-9]+$ ]]; then
      echo "functional: '$id' is not a criterion id spelled AC_<NNNN>_<n>" >&2
      exit 2
    fi
    expr="${expr:+$expr or }${id}_"
  done
  selection=(-k "$expr")
fi

bash scripts/local-secrets.sh
uv run playwright install chromium >/dev/null

teardown() { docker compose down --volumes --remove-orphans >/dev/null 2>&1 || true; }
trap teardown EXIT

if ! docker compose up --detach --build --wait --wait-timeout 300; then
  docker compose ps
  docker compose logs --tail 40
  exit 1
fi

mkdir -p test-results
uv run pytest tests/functional --junitxml=test-results/functional.xml "${selection[@]}"
