---
id: T18
title: "Test pledging in the browser"
layer: "tests"
deps: ["T15"]
external: []
acs: ["AC-01", "AC-02", "AC-03", "AC-05", "AC-06", "AC-07", "AC-08", "AC-15", "AC-16", "AC-21", "AC-22", "AC-23", "AC-24"]
files_hint: ["tests/functional/conftest.py", "tests/functional/test_pledging.py"]
owner: "Igor Roid"
estimate: "L"
status: "todo"
---

# T18 — Test pledging in the browser

## Why

[PRD §5](../PRD.md), US-01, US-02, US-03 and US-06.

## What

- Fixtures for members, a project in a given stage and verified investors, for T19 to use as well.
- Tests through the browser for making, changing and taking back a pledge, and for every refusal.

## Definition of Done

- [ ] every listed criterion has its own test, error cases included
- [ ] each change is checked by loading the page again (freshness, PRD §6)
- [ ] AC-07 uses two real browser windows
- [ ] `make lint test` passes

## Notes

- `scripts/functional.sh` selects tests by `AC_<NNNN>_<n>`, but this PRD numbers its criteria `AC-01`. Settle the names in `/sdlc:plan-tests`.
- Steps 2 to 6 may already have such fixtures; reuse them.
