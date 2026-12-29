---
id: T4
title: "Define pledging conditions, funding coverage and what Funding asks other modules"
layer: "domain"
deps: []
external: []
acs: ["AC-10", "AC-11", "AC-12", "AC-15", "AC-16", "AC-21", "AC-22"]
files_hint: ["src/portal/funding/domain/conditions.py", "src/portal/funding/domain/coverage.py", "src/portal/funding/domain/readers.py", "tests/factories/readers.py", "tests/unit/funding/test_conditions.py", "tests/unit/funding/test_coverage.py"]
owner: "Igor Roid"
estimate: "M"
status: "todo"
---

# T4 — Define pledging conditions, funding coverage and what Funding asks other modules

## Why

Steps 3 to 6 are not built, so Funding first states what it needs from them, as the table in [SAD §5](../sad.md) lists it. See also [ADR 0004](../adr/0004-read-investor-role-through-participation.md).

## What

- `readers.py`: typed protocols for Accounts (administrator or not, verification state, display names), Projects (owner, stage, ask, currency) and Participation (role). Every read accepts the caller's open transaction.
- `conditions.py`: the list of missing conditions, with the four names of the [contract](../contracts/openapi.yaml), and the typed error that carries them.
- `coverage.py`: coverage in integer arithmetic, as the string the contract describes.
- Fakes of the three protocols for the unit tests.

## Definition of Done

- [ ] one, two and three missing conditions are all named; pending and missing verification are told apart (AC-15, AC-16, AC-21, AC-22)
- [ ] coverage: 0, `<0.1`, 13.3 rounded down, 20 and 25 for 10,000 against 50,000 and 40,000, and above 100 (AC-10, AC-11, AC-12)
- [ ] no floating-point number is used
- [ ] `make lint test` passes

## Notes

- Adding protocols keeps T5 to T9 independent of steps 3 to 6. T10 connects the real modules.
- Shares `domain/__init__.py` with T3; use the content given there.
