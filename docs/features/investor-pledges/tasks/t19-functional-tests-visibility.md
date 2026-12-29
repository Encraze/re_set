---
id: T19
title: "Test visibility and automatic withdrawal in the browser"
layer: "tests"
deps: ["T13", "T16", "T18"]
external: []
acs: ["AC-09", "AC-10", "AC-11", "AC-12", "AC-13", "AC-14", "AC-17", "AC-18", "AC-19"]
files_hint: ["tests/functional/conftest.py", "tests/functional/test_funding_visibility.py"]
owner: "Igor Roid"
estimate: "L"
status: "todo"
---

# T19 — Test visibility and automatic withdrawal in the browser

## Why

[PRD §5](../PRD.md), US-04, US-05, US-07 and US-08, and [SAD §10, QG-1](../sad.md).

## What

- Request the figures and the list as a visitor, a member, another investor, the investor and the idea owner.
- Remove a verification, leave a project, switch role and change the ask, then load the page again.

## Definition of Done

- [ ] each role sees exactly its own data, checked in the API's answer and on the page
- [ ] the project page's own answer holds no ask for a visitor (AC-18)
- [ ] a published project's currency cannot be changed, and pledges stay in it (AC-19)
- [ ] the investor sees date and cause of an automatic withdrawal, and the idea owner sees no cause
- [ ] `make lint test` passes

## Notes

- AC-19's refusal and part of AC-18 are built in step 3. This task proves them together with pledges; a failure there belongs to step 3.
