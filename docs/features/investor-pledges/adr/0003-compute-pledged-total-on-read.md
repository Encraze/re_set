---
status: Accepted
owner: "Igor Roid"
reviewers: ["Tech Lead", "Security Lead"]
updated_at: "2026-12-28"
feature_size: M
stage: "04-05"
ticket: "none (roadmap step 7)"
---

# 0003 — Compute the pledged total on read

- **Status:** Accepted
- **Date:** 2026-12-28
- **Deciders:** Igor Roid

## Context

Every member who opens a project page sees the pledged total and the date it last changed. The total must match the standing pledges exactly and show a change on the next page load. The pilot expects about 100 members, so a project holds at most about 100 standing pledges.

## Decision drivers

- 100% of pledged totals equal the sum of the project's standing pledges (PRD §6, accuracy).
- 100% of page loads that start after a confirmed change show it (PRD §6, freshness).
- p95 ≤ 300 ms for loading the funding figures (PRD §6).

## Considered options

1. **Compute on read** — each request sums the project's standing pledges through an index.
2. **Store the total** — a row per project is updated in the same transaction as every pledge change.

## Decision outcome

**Chosen:** Option 1. A total that is stored nowhere cannot drift, and at the pilot's size the sum is cheap. The last-changed date is the latest change among all the project's pledges, withdrawn ones included, so it needs no storage either.

## Consequences

**Positive**
- Accuracy holds by construction, and the daily check becomes a second line of defence.
- Investors pledging on the same project do not wait for each other on a shared row.
- An automatic withdrawal touches only the pledges themselves.

**Negative**
- Every page load repeats the sum.
- Showing totals for many projects in one list would need a grouped query or a stored total.

**Neutral**
- A stored total can be added later and filled from the pledges. Revisit when p95 passes 300 ms or when totals appear in the list of projects.

## Links

- PRD: [PRD](../PRD.md) §6, AC-06, AC-10, AC-11, AC-12
- SAD: [sad.md](../sad.md) §4, §7
- Related ADR: [0002](./0002-keep-pledge-rows-with-an-append-only-change-journal.md)
