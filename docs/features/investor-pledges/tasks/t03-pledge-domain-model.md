---
id: T3
title: "Model the pledge with its amount, journal entries and rules"
layer: "domain"
deps: []
external: []
acs: ["AC-02", "AC-07", "AC-23", "AC-24"]
files_hint: ["src/portal/funding/domain/pledge.py", "src/portal/funding/domain/errors.py", "tests/factories/pledges.py", "tests/unit/funding/test_pledge.py"]
owner: "Igor Roid"
estimate: "M"
status: "todo"
---

# T3 — Model the pledge with its amount, journal entries and rules

## Why

The database enforces only uniqueness, so the code keeps the rest: [data-model.md, "Rules the code must keep"](../data-model.md).

## What

- The pledge with making, changing and withdrawing. Each returns the journal entry that goes with it.
- The amount, currency, journal kinds and withdrawal causes, limited to the values in the data model.
- The limit of 10 accepted makings or changes per minute, as a rule over a given count.
- Typed errors: pledge exists, pledge changed (with its current state), too many changes, not allowed, pledge not found, project not found, invalid amount.
- The factories `new_pledge` and `new_withdrawn_pledge` that the data model asks for.

## Definition of Done

- [ ] amount: 1 and 999,999,999,999,999 pass; empty, 0, negative, a fraction, text and 16 digits fail (AC-02)
- [ ] an outdated version is refused, and a withdrawn pledge never stands again (AC-07)
- [ ] the same amount yields no entry and moves neither version nor date (AC-24)
- [ ] the 10th change passes and the 11th is refused; a withdrawal never counts (AC-23)
- [ ] no error message holds an amount
- [ ] `make lint test` passes

## Notes

- Runs in parallel with T4, and both need the package file `domain/__init__.py`. Use the same content in both: `"""Funding's rules, free of any database or web code."""`
