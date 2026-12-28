---
status: Accepted
owner: "Igor Roid"
reviewers: ["Tech Lead", "Security Lead"]
updated_at: "2026-12-28"
feature_size: M
stage: "04-05"
ticket: "none (roadmap step 7)"
---

# 0002 — Keep pledge rows with an append-only change journal

- **Status:** Accepted
- **Date:** 2026-12-28
- **Deciders:** Igor Roid

## Context

An investor can change a pledge, take it back and pledge again. Pages need only the current state. The KPIs need more: KPI-1 asks for the funding coverage 90 days after a project opened for pledges, and KPI-4 for the pledges lost to removed verification. AC-23 needs the number of changes in the last minute. History that is overwritten cannot be recovered later.

## Decision drivers

- KPI-1 and KPI-4 (PRD §7).
- At most 10 accepted makings or changes per minute per investor across all projects (AC-23).
- One standing pledge per investor and project (AC-03), which the database should enforce.
- An outdated change never brings a withdrawn pledge back (AC-07).

## Considered options

1. **Pledge rows plus a change journal** — a row holds the current state, and an append-only table records every making, change and withdrawal.
2. **Pledge rows only** — a row holds the current amount, dates and withdrawal cause, and old amounts are lost.
3. **A journal only** — the current state is derived from recorded events each time (event sourcing).

## Decision outcome

**Chosen:** Option 1. The row keeps reads and the uniqueness rule simple, and the journal gives the pledged amounts for any date and supplies the rate limit without another counter.

Each pledge is a row of its own, and a withdrawn one also holds the date and cause, because its investor sees both (AC-09, AC-17). Pledging again after a withdrawal adds a new row, and the old one stays withdrawn for good. A journal entry records the pledge, what happened, the amount, the withdrawal cause and the time. Both tables are written in the same transaction, and journal entries are never changed.

## Consequences

**Positive**
- KPI-1 and KPI-4 can be computed later, for any date. KPI-1 also needs the funding ask of that date, so Projects must keep every change of the ask (SAD §5).
- The daily check has two independent sources to compare.
- A withdrawn pledge cannot return, because nothing turns its row back.

**Negative**
- Every change writes to two tables, and a withdrawal cause is stored in both.
- More confidential data is stored, and it grows. How long it is kept is open (SAD §11).

**Neutral**
- PRD §3 parks showing pledge history to people. The journal is internal, and no route returns it; what people see comes from the pledge rows.

## Links

- PRD: [PRD](../PRD.md) §7, AC-03, AC-07, AC-13, AC-23, AC-24
- SAD: [sad.md](../sad.md) §4, §8
- Related ADR: [0003](./0003-compute-pledged-total-on-read.md)
