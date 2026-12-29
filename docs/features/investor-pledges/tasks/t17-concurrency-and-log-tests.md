---
id: T17
title: "Prove that pledges cannot outlive a verification and amounts stay out of logs"
layer: "tests"
deps: ["T13"]
external: []
acs: ["AC-03", "AC-09", "AC-17"]
files_hint: ["tests/integration/funding/test_concurrency.py", "tests/integration/test_log_confidentiality.py"]
owner: "Igor Roid"
estimate: "M"
status: "todo"
---

# T17 — Prove that pledges cannot outlive a verification and amounts stay out of logs

## Why

[SAD §10, QG-1 and QG-2](../sad.md), [ADR 0005](../adr/0005-run-pledge-transactions-at-serializable-isolation.md), and the confidentiality target in [PRD §6](../PRD.md).

## What

- Run a pledge and the removal of the same investor's verification at once, many times. Do the same for leaving the project.
- Pledge a recognisable amount, force a validation error and a database error, then search the logs of every container.

## Definition of Done

- [ ] no standing pledge remains after any run
- [ ] two simultaneous pledges leave exactly one (AC-03)
- [ ] the amount appears in no log, PostgreSQL's included
- [ ] the daily check reports nothing afterwards
- [ ] `make lint test` passes

## Notes

- Feeds the security review that PRD §6.1 requires.
- Confirm that the log search can fail: plant the amount once and see it found.
