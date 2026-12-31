#!/usr/bin/env bash
# Report the state of the work that exists only on this machine, for a /loop to poll:
#   sh scripts/local-health.sh
# It prints the Alembic history across all local branches, the branches that are not pushed, the
# uncommitted files, and whether lint, types and unit tests pass. The first line says CHANGED or
# UNCHANGED against the previous run. It changes no project file; the previous report is kept
# inside .git. It exits 0 whatever it finds, because a finding is a report and not a failure.
if [ -z "${BASH_VERSION:-}" ]; then exec bash "$0" "$@"; fi
set -uo pipefail
cd "$(dirname "$0")/.."
unset VIRTUAL_ENV

last="$(git rev-parse --git-path local-health.last)"
work="$(mktemp -d)"
trap 'rm -r "$work"' EXIT

# Every revision of every local branch as "<down_revision> <file>"; a parent with two different
# children is a second Alembic head once the branches merge.
migrations() {
  local branch file parent
  git for-each-ref --format='%(refname:short)' refs/heads | while read -r branch; do
    git ls-tree --name-only "$branch" migrations/versions/ | grep '\.py$' | while read -r file; do
      parent="$(git show "$branch:$file" | sed -nE 's/^down_revision[^=]*= *"?([^"]*)"?.*/\1/p')"
      echo "$parent $(basename "$file" .py)"
    done
  done | sort -u >"$work/revisions"
  local forks
  forks="$(cut -d' ' -f1 "$work/revisions" | uniq -d)"
  if [ -z "$forks" ]; then
    echo "migrations: one linear history"
  else
    for parent in $forks; do
      echo "migrations: FORK after $parent: $(sed -n "s/^$parent //p" "$work/revisions" | paste -sd' ')"
    done
  fi
}

unpushed() {
  git for-each-ref --format='%(refname:short)' refs/heads | while read -r branch; do
    count="$(git rev-list --count "$branch" --not --remotes)"
    [ "$count" -eq 0 ] || echo "not pushed: $branch, $count commit(s)"
  done
}

check() {
  local name="$1"
  shift
  if "$@" >"$work/$name.log" 2>&1; then echo "$name: green"; else
    echo "$name: RED, $(grep -E '^(FAILED|ERROR)|error:|Found [0-9]+ error|Would reformat' "$work/$name.log" | head -3 | paste -sd';')"
  fi
}

check lint uv run ruff check . >"$work/1" &
check types uv run mypy src >"$work/2" &
check tests uv run pytest tests/unit -q -p no:cacheprovider >"$work/3" &
{
  migrations
  unpushed
  echo "uncommitted files: $(git status --porcelain | wc -l | tr -d ' ')"
} >"$work/0"
wait
cat "$work"/[0-3] >"$work/report"

if cmp -s "$work/report" "$last"; then echo "UNCHANGED"; else echo "CHANGED"; fi
cat "$work/report"
cp "$work/report" "$last"
