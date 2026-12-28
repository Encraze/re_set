---
status: Accepted
owner: "Igor Roid"
reviewers: ["Tech Lead", "Security Lead"]
updated_at: "2026-12-28"
feature_size: M
stage: "04-05"
ticket: "none (roadmap step 7)"
---

# 0005 — Run pledge transactions at serializable isolation

- **Status:** Accepted
- **Date:** 2026-12-28
- **Deciders:** Igor Roid

## Context

Whether someone may pledge depends on rows of other modules: their verification and their role on the project. Those can change while the pledge is being saved. At PostgreSQL's default isolation, a pledge could check the old verification and commit just after the administrator's removal looked for pledges to withdraw. It would then stand for good.

## Decision drivers

- The pledged total counts only pledges from investors who are still verified and still in the project (PRD §2).
- The interfaces of Accounts and Participation are not built yet, and what they must support is decided now.
- p95 ≤ 500 ms for making, changing or withdrawing a pledge (PRD §6).

## Considered options

1. **Row locks on the conditions** — the pledge reads the verification and role with a shared lock, so they cannot change until it commits.
2. **Serializable isolation** — PostgreSQL detects transactions whose combined result no one-after-another order could give, cancels one, and the application runs it again.

## Decision outcome

**Chosen:** Option 2. The other modules need no locking reads, and nobody has to maintain a lock order across modules. The same mode also protects the count behind the rate limit, with no extra lock.

These transactions run at serializable isolation: making, changing and taking back a pledge, and the two coordinated withdrawals of [ADR 0001](./0001-coordinate-pledge-withdrawal-in-the-api-block.md). One helper in `src/portal/db.py` opens them and runs a cancelled one again, up to three times in all. After that the person is asked to repeat the action.

It works only because the withdrawal and the status change share one transaction. That transaction reads the pledges and writes the verification, while a pledge reads the verification and writes the pledges. PostgreSQL recognises this circle and cancels one of them. With separate transactions there would be no circle to recognise.

## Consequences

**Positive**
- A pledge can never outlive the verification or role it was based on.
- Modules built in steps 4 and 6 offer ordinary reads.

**Negative**
- Every transaction that takes part must use this mode. One that forgets is unprotected, and nothing reports it.
- PostgreSQL sometimes cancels transactions that did not conflict, most often on small tables that it reads whole. The number of repeats must be watched in the load test.
- A use case may run more than once, so it must have no effect outside the database.

**Neutral**
- Reading the figures stays at the default isolation. The total and its date come from one query and agree with each other. The ask, verification and role are read separately, so a change in between can show for one page load; nothing is decided from it, because making a pledge checks everything again.
- The version column still answers the investor with two windows open (AC-07); isolation does not cover that case.

## Links

- PRD: [PRD](../PRD.md) §2, AC-07, AC-09, AC-17, AC-23
- SAD: [sad.md](../sad.md) §4, §6, §10 QG-2
- Related ADR: [0001](./0001-coordinate-pledge-withdrawal-in-the-api-block.md)
