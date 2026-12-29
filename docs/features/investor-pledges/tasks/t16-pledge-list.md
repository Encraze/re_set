---
id: T16
title: "Show the idea owner the list of pledges"
layer: "ui"
deps: ["T14"]
external: []
acs: ["AC-13", "AC-14"]
files_hint: ["web/src/components/PledgeList.vue", "web/src/components/PledgeList.spec.ts", "web/src/views"]
owner: "Igor Roid"
estimate: "M"
status: "todo"
---

# T16 — Show the idea owner the list of pledges

## Why

US-05: [SAD §6, flow 7](../sad.md).

## What

- The list on the project page: name, amount and date of the last change. A withdrawn pledge has its label and withdrawal date.
- Offer it only where step 3's page answer says that the person is the idea owner.

## Definition of Done

- [ ] withdrawn rows show the last amount, the label and the date, and no cause (AC-13)
- [ ] a refusal shows that only the idea owner sees individual pledges (AC-14)
- [ ] further pages load, and an empty list says so
- [ ] `make lint test` passes

## Notes

- Hiding the list is a convenience. T11 is what protects it.
- Runs in parallel with T15.
