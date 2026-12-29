---
id: T5
title: "Store and query pledges with their change journal"
layer: "infra"
deps: ["T1", "T2", "T3"]
external: []
acs: ["AC-03", "AC-07", "AC-13", "AC-23"]
files_hint: ["src/portal/funding/infrastructure", "src/portal/funding/application/__init__.py", "tests/integration/funding/test_repository.py"]
owner: "Igor Roid"
estimate: "L"
status: "todo"
---

# T5 — Store and query pledges with their change journal

## Why

Derives from [data-model.md](../data-model.md) (tables, indexes), [ADR 0002](../adr/0002-keep-pledge-rows-with-an-append-only-change-journal.md) and [ADR 0003](../adr/0003-compute-pledged-total-on-read.md).

## What

- The two tables in SQLAlchemy, and a repository that works on a transaction it is given and returns domain objects.
- Writes: insert or update a pledge with its journal entry; an update checks the version.
- Queries for changes: one pledge; the standing pledge on a project; all standing pledges of an investor; accepted makings and changes in the last minute.
- Queries for reading: total and last-changed date in one query; own latest pledge; latest pledge of each investor, paged by cursor.
- Queries for the daily check: totals from the pledges and from the journal; all standing pledges.

## Definition of Done

- [ ] pledge and journal entry are saved together or not at all
- [ ] an update with an old version changes nothing (AC-07)
- [ ] a second standing pledge is reported as such (AC-03), and pledging after a withdrawal adds a new row
- [ ] the total leaves out withdrawn pledges, while the last-changed date counts them
- [ ] the list has one row per investor, newest made first, then by id (AC-13), and pages forward and back
- [ ] `make lint test` passes

## Notes

- Largest backend task. If it passes 500 lines, split off the reading and daily-check queries.
- CI fails below 80% unit coverage, and integration tests do not count toward it. Keep logic in the domain, where unit tests reach it.
- Creates `application/__init__.py`, so that T6 to T9 do not each add it.
