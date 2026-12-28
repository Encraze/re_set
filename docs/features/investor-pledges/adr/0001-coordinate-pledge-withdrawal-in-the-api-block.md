---
status: Accepted
owner: "Igor Roid"
reviewers: ["Tech Lead", "Security Lead"]
updated_at: "2026-12-28"
feature_size: M
stage: "04-05"
ticket: "none (roadmap step 7)"
---

# 0001 — Coordinate pledge withdrawal in the API block, in one transaction

- **Status:** Accepted
- **Date:** 2026-12-28
- **Deciders:** Igor Roid

## Context

When an administrator removes an investor's verification, or an investor leaves a project or switches role, the pledges concerned must become withdrawn (AC-09, AC-17). The change starts in Accounts or Participation, and the pledges belong to Funding. Dependencies run from Funding to those modules and never back, so they cannot call Funding themselves. No module has an interface yet, so the first solution becomes the pattern for later features.

## Decision drivers

- 100% of page loads that start after a confirmed change show it (PRD §6, freshness).
- The pledged total counts only pledges from investors who are still verified and still in the project (PRD §2).
- Dependencies between modules run one way, with no cycle (the tree, decision 0002).
- Little to run: no new process without a named need (the tree, quality goal 1).

## Considered options

1. **An in-process event in the same transaction** — Accounts and Participation announce the change, and Funding, subscribed at start-up, withdraws the pledges.
2. **The API block calls both modules** — the route asks Funding to withdraw the pledges and the other module to change the status.
3. **A queue table with a background worker** — the change is recorded, and a separate process withdraws the pledges later.

For option 2, three ways to handle a failure between the calls were considered: one shared transaction; separate transactions with a second withdrawal after the status change; and separate transactions with the gap accepted.

## Decision outcome

**Chosen:** Option 2, with one shared transaction. The route opens the transaction, asks Funding to withdraw the pledges first, and then asks Accounts or Participation to change the status. If either step fails, everything rolls back and the person repeats the action. The author preferred to see the whole sequence in one place, and set its order.

The shared transaction is needed. With separate ones, the investor is still verified between the two steps and could make a new pledge that nothing would withdraw.

Funding still checks the caller itself, because it runs before the other module does: an administrator may withdraw for a removed verification, and an investor for their own leaving.

## Consequences

**Positive**
- The sequence is readable in one route, with no hidden subscriber.
- No state exists in which a verification is gone and its pledges still count.
- No new process, table or library.

**Negative**
- Two routes of the API block now carry a business rule and open a transaction, against two rules of the tree.
- Any new route or script that changes a verification or role must remember to call Funding. The daily check finds pledges that were missed.
- The operations of Accounts, Participation and Funding that take part must accept a transaction opened by the caller, while the tree lets modules pass only ids and plain data. The tree needs a note on all three exceptions.
- While Funding fails, a verification cannot be removed.

**Neutral**
- Moving to option 1 later would change the two routes and add an event to two modules.

## Links

- PRD: [PRD](../PRD.md) AC-09, AC-17, US-07
- SAD: [sad.md](../sad.md) §4, §6 flow 2
- Related ADR: [0005](./0005-run-pledge-transactions-at-serializable-isolation.md), which relies on the shared transaction
