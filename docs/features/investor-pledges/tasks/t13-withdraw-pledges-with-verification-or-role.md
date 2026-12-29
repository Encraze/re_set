---
id: T13
title: "Withdraw pledges when a verification is removed or an investor leaves"
layer: "ports"
deps: ["T12"]
external: ["roadmap step 4", "roadmap step 6"]
acs: ["AC-09", "AC-17"]
files_hint: ["src/portal/api", "tests/integration/funding/test_coordinated_withdrawal.py"]
owner: "Igor Roid"
estimate: "M"
status: "blocked"
---

# T13 — Withdraw pledges when a verification is removed or an investor leaves

## Why

[ADR 0001](../adr/0001-coordinate-pledge-withdrawal-in-the-api-block.md), [SAD §6, flows 2 and 6](../sad.md).

**Waits for:** roadmap step 4 (investor verification), step 6 (joining a project).

## What

- Steps 4 and 6 build the routes that remove a verification, leave a project and switch role. Change them to open one serializable transaction, ask Funding to withdraw first, and then change the status.
- Pass the cause: `verification_removed`, `left_project` or `role_changed`.

## Definition of Done

- [ ] removing a verification withdraws the pledges on both projects (AC-17)
- [ ] leaving and switching role withdraw the one pledge, each with its cause (AC-09)
- [ ] a failure in either module rolls back both
- [ ] regaining the verification or rejoining brings nothing back
- [ ] 503 `try-again` after the third failed try
- [ ] `make lint test` passes

## Notes

- The only place where the API block may hold a rule and open a transaction (ADR 0001).
- Look for every other route or script that changes a verification or role; each needs the same call.
