---
id: T11
title: "Add the routes that read figures and the list"
layer: "ports"
deps: ["T10"]
external: ["roadmap step 2"]
acs: ["AC-10", "AC-11", "AC-12", "AC-13", "AC-14", "AC-18"]
files_hint: ["src/portal/api/funding_routes.py", "src/portal/api/funding_models.py", "src/portal/api", "src/portal/main.py", "tests/unit/api/test_funding_read_routes.py"]
owner: "Igor Roid"
estimate: "M"
status: "blocked"
---

# T11 — Add the routes that read figures and the list

## Why

`getProjectFunding` and `listProjectPledges` in [openapi.yaml](../contracts/openapi.yaml).

**Waits for:** roadmap step 2 (sign-in).

## What

- The two routes with their answer models and `Cache-Control: no-store`.
- Let the figures route through step 2's request filter without a session.
- Map Funding's errors for these routes in step 2's error handler.

## Definition of Done

- [ ] a visitor gets 200 with `visibility: visitor` and nothing else (AC-18)
- [ ] the list answers 401 without a session and 403 to anyone but the idea owner (AC-14)
- [ ] list rows hold no withdrawal cause (AC-13), and paging follows the contract
- [ ] amounts are strings of digits
- [ ] `make lint test` passes

## Notes

- Step 2 builds the session, the request filter and the error handler (`src/portal/api/problems.py`). Extend them.
- `src/portal/api` is shared with T12 and T13, which run after this task.
