---
id: T15
title: "Let an investor make, change and take back a pledge"
layer: "ui"
deps: ["T14"]
external: []
acs: ["AC-01", "AC-02", "AC-03", "AC-06", "AC-07", "AC-08", "AC-09", "AC-17", "AC-21", "AC-22", "AC-23", "AC-24"]
files_hint: ["web/src/components/PledgeForm.vue", "web/src/components/PledgeForm.spec.ts", "web/src/components/FundingPanel.vue"]
owner: "Igor Roid"
estimate: "L"
status: "todo"
---

# T15 — Let an investor make, change and take back a pledge

## Why

US-01, US-02 and US-03: [SAD §6, flows 1, 4 and 5](../sad.md).

## What

- Inside the panel: a form to pledge or change with a confirmation step, a button to take back without a reason, and the investor's own pledge.
- A withdrawn pledge with its date and its cause in plain words.

## Definition of Done

- [ ] the confirmation says that a pledge is non-binding and moves no money (AC-01)
- [ ] `pledge-exists` offers to change that pledge (AC-03)
- [ ] `pledge-changed` shows the pledge as it is now and lets the investor act on it again (AC-07)
- [ ] each withdrawal cause has its own text (AC-09, AC-17)
- [ ] outside the funding stage a standing pledge can still be changed and taken back (AC-21)
- [ ] 422, 429 and 503 each show their message
- [ ] `make lint test` passes

## Notes

- Amounts stay strings; never turn them into a JavaScript number.
- Runs in parallel with T16.
