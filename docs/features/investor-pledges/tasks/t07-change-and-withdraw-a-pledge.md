---
id: T7
title: "Change, take back and automatically withdraw pledges"
layer: "app"
deps: ["T4", "T5"]
external: []
acs: ["AC-06", "AC-07", "AC-08", "AC-09", "AC-14", "AC-17", "AC-21", "AC-23", "AC-24"]
files_hint: ["src/portal/funding/application/change_pledge.py", "src/portal/funding/application/withdraw_pledges.py", "tests/unit/funding/test_change_pledge.py", "tests/unit/funding/test_withdraw_pledges.py", "tests/integration/funding/test_change_and_withdraw.py"]
owner: "Igor Roid"
estimate: "L"
status: "todo"
---

# T7 — Change, take back and automatically withdraw pledges

## Why

US-02, US-03 and US-07: [SAD §6, flows 2, 4, 5 and 6](../sad.md), [ADR 0001](../adr/0001-coordinate-pledge-withdrawal-in-the-api-block.md).

## What

- Change: checks in the order of flow 4: amount, investor, version, same amount, limit.
- Take back: investor and version only. Neither stage nor limit is checked.
- Automatic withdrawal: all pledges of an investor, or the one on a project, with the cause, inside the caller's transaction. It checks that the caller is an administrator, or the investor who is leaving.

## Definition of Done

- [ ] 5,000 to 8,000 raises the total by 3,000 and moves the date (AC-06)
- [ ] an outdated change or withdrawal is refused with the current pledge (AC-07)
- [ ] someone else's pledge is refused and logged as a security event without an amount (AC-14)
- [ ] the same amount is accepted with nothing recorded, even at the limit (AC-24)
- [ ] change and withdrawal work in every stage (AC-21), and a withdrawal works at the limit (AC-23)
- [ ] automatic withdrawal covers both projects of an investor (AC-17), does nothing without a standing pledge, and never commits by itself
- [ ] `make lint test` passes

## Notes

- Runs in parallel with T6, T8 and T9; no file is shared.
