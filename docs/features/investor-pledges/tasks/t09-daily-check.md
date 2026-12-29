---
id: T9
title: "Write the daily check of totals and standing pledges"
layer: "app"
deps: ["T4", "T5"]
external: []
acs: []
files_hint: ["src/portal/funding/application/daily_check.py", "tests/unit/funding/test_daily_check.py", "tests/integration/funding/test_daily_check.py"]
owner: "Igor Roid"
estimate: "M"
status: "todo"
---

# T9 — Write the daily check of totals and standing pledges

## Why

The accuracy target in [PRD §6](../PRD.md) and the risk in [SAD §11](../sad.md) that a new route forgets to withdraw pledges. Specified in SAD §7.

## What

- Compare each project's total with the total from the change journal.
- List standing pledges whose investor is no longer verified or no longer an investor on the project.
- Report counts and ids only.

## Definition of Done

- [ ] sound data gives an empty report
- [ ] each of the three planted faults is found and named by id
- [ ] the report holds no amount
- [ ] `make lint test` passes

## Notes

- No acceptance criterion of its own. It serves the accuracy target and guards AC-09 and AC-17.
- T10 adds the command that runs it. The daily schedule waits for the production host (GAP-0002) and is not in this epic.
