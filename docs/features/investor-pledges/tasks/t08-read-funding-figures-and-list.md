---
id: T8
title: "Read the funding figures and the idea owner's list"
layer: "app"
deps: ["T4", "T5"]
external: []
acs: ["AC-10", "AC-11", "AC-12", "AC-13", "AC-14", "AC-15", "AC-16", "AC-18", "AC-21", "AC-22"]
files_hint: ["src/portal/funding/application/read_funding.py", "tests/unit/funding/test_read_funding.py", "tests/integration/funding/test_read_funding.py"]
owner: "Igor Roid"
estimate: "M"
status: "todo"
---

# T8 — Read the funding figures and the idea owner's list

## Why

US-04, US-05, US-06 and US-08: [SAD §6, flows 3 and 7](../sad.md), [ADR 0003](../adr/0003-compute-pledged-total-on-read.md).

## What

- Figures: nothing for a visitor. For a member: total, ask, coverage, last-changed date, missing conditions and their own latest pledge.
- List: only for the idea owner, with display names and without the withdrawal cause.

## Definition of Done

- [ ] a visitor's answer holds no figure (AC-18)
- [ ] no pledge ever: total 0, coverage 0, no date; all withdrawn: total 0 with a date (AC-11)
- [ ] a new ask changes the coverage but not the total or its date (AC-12)
- [ ] a member who is not the idea owner is refused the list, and this is logged as a security event (AC-14)
- [ ] the list's type has no field for the withdrawal cause (AC-13)
- [ ] `make lint test` passes

## Notes

- Reads use the default isolation (ADR 0005).
