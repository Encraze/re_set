---
id: T2
title: "Add the serializable transaction helper and keep amounts out of logs"
layer: "infra"
deps: []
external: []
acs: []
files_hint: ["src/portal/db.py", "compose.yaml", "tests/unit/test_db.py", "tests/integration/conftest.py", "tests/integration/test_db.py", ".github/workflows/ci.yml"]
owner: "Igor Roid"
estimate: "L"
status: "todo"
---

# T2 — Add the serializable transaction helper and keep amounts out of logs

## Why

Every pledge change depends on the helper ([ADR 0005](../adr/0005-run-pledge-transactions-at-serializable-isolation.md)), and [SAD §8 and §11](../sad.md) put the log measures first, before any amount is stored.

## What

- In `src/portal/db.py`: a helper that runs a function in a serializable transaction, runs it again on a serialization failure or deadlock, and raises a typed error after the third try. It also accepts work that spans several modules, for T13.
- Create the engine with statement parameters hidden. Add a function that describes a database error by its code and constraint name only.
- In `compose.yaml`: make PostgreSQL log errors without the detail text, which can quote a row.
- Create the database fixture in `tests/integration/conftest.py` and a CI step that runs `tests/integration`.

## Definition of Done

- [ ] unit tests: success, success on the third try, failure after the third try
- [ ] integration test: two conflicting transactions both end in a consistent state
- [ ] a unique violation with a recognisable value leaves that value in neither log
- [ ] each repeat, and each time the helper gives up, writes one log line without amounts (SAD §7)
- [ ] `make lint test` passes

## Notes

- No acceptance criterion of its own: it serves PRD §6 (confidentiality) and AC-07, AC-09, AC-17 and AC-23 through later tasks.
- Step 2 also plans `tests/integration/conftest.py`. If it exists by then, extend it.
- The function passed in may run more than once, so it must have no effect outside the database.
