---
id: T6
title: "Make a pledge"
layer: "app"
deps: ["T4", "T5"]
external: []
acs: ["AC-01", "AC-02", "AC-03", "AC-05", "AC-15", "AC-16", "AC-21", "AC-22", "AC-23"]
files_hint: ["src/portal/funding/application/make_pledge.py", "tests/unit/funding/test_make_pledge.py", "tests/integration/funding/test_make_pledge.py"]
owner: "Igor Roid"
estimate: "M"
status: "todo"
---

# T6 — Make a pledge

## Why

US-01: [PRD §5](../PRD.md), [SAD §6, flow 1](../sad.md).

## What

- One use case in one serializable transaction. It checks in the order of flow 1: missing conditions, existing pledge, limit, then saves.
- The pledge takes the project's currency.

## Definition of Done

- [ ] accepted: the pledge stands at version 1 with a `made` entry (AC-01)
- [ ] an idea owner who meets the conditions pledges like anyone else (AC-05)
- [ ] each refusal carries what the contract needs: all missing conditions (AC-22), or the existing pledge (AC-03)
- [ ] two pledges by the same investor at once leave one pledge, and the other gets "pledge exists"
- [ ] `make lint test` passes

## Notes

- When two pledges collide, PostgreSQL may report a unique violation instead of a serialization failure. Run the transaction again in that case, so that the investor sees their existing pledge.
