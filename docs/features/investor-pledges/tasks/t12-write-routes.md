---
id: T12
title: "Add the routes that make, change and withdraw a pledge"
layer: "ports"
deps: ["T11"]
external: []
acs: ["AC-01", "AC-02", "AC-03", "AC-06", "AC-07", "AC-08", "AC-14", "AC-21", "AC-22", "AC-23", "AC-24"]
files_hint: ["src/portal/api/funding_routes.py", "src/portal/api/funding_models.py", "src/portal/api", "tests/unit/api/test_funding_write_routes.py"]
owner: "Igor Roid"
estimate: "M"
status: "todo"
---

# T12 — Add the routes that make, change and withdraw a pledge

## Why

`makePledge`, `changePledge` and `withdrawPledge` in [openapi.yaml](../contracts/openapi.yaml).

## What

- The three routes with request models that refuse unknown fields.
- Map the remaining errors: 409 with its extra data, 429, and 503 after the third try.
- Replace FastAPI's default 422 answer, which repeats the value that was sent.
- Log an unexpected database error with T2's function.

## Definition of Done

- [ ] one test per status of each operation
- [ ] 422 names the field with the message of AC-02 and never holds the value
- [ ] 409 carries all missing conditions, or the current pledge (AC-03, AC-07, AC-22)
- [ ] a forced database error leaves no amount in the answer or the log
- [ ] `make lint test` passes

## Notes

- If the code has to differ from the contract, change its source and run `/sdlc:api-forge investor-pledges --reconcile`; see [the sync report](../contracts/api-sync-report.md).
