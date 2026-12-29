---
id: T20
title: "Measure latency and throughput under load"
layer: "tests"
deps: ["T12"]
external: []
acs: []
files_hint: ["scripts/load"]
owner: "Igor Roid"
estimate: "M"
status: "todo"
---

# T20 — Measure latency and throughput under load

## Why

The latency and throughput targets in [PRD §6](../PRD.md) and [SAD §10, QG-3](../sad.md).

## What

- A repeatable script that fills the pilot's data (about 100 members, up to 100 standing pledges on a project), runs the mix and reads the durations from the request log.
- Report how often a transaction ran again (ADR 0005).

## Definition of Done

- [ ] all three targets are met, or the shortfall is reported with numbers
- [ ] the number of repeated and abandoned transactions is reported
- [ ] `make lint test` passes

## Notes

- **Needs a decision first:** which load-testing tool. It is open in SAD §11, and a new tool needs Igor Roid's approval.
- Spread the writes over many investors: one investor may make only 10 changes a minute (AC-23).
- Needs step 2's request log with durations.
