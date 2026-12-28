---
status: Accepted
owner: "Igor Roid"
reviewers: ["Tech Lead", "Security Lead"]
updated_at: "2026-12-28"
feature_size: M
stage: "04-05"
ticket: "none (roadmap step 7)"
---

# 0004 — Read the investor role through Participation

- **Status:** Accepted
- **Date:** 2026-12-28
- **Deciders:** Igor Roid

## Context

Only a member who joined the project as an investor may pledge (AC-01, AC-16), and Participation holds that role. The documents disagree on whether Funding may ask for it. The tree's building block view lists Participation among the modules Funding uses. `ARCHITECTURE.md` and `docs/bc-map.md` in this repository allow Funding to reach only Accounts and Projects.

## Decision drivers

- The module that owns the data decides authorisation, before any change (the tree, authentication and authorisation).
- Every missing condition is named at once (AC-22).
- No cycle between modules (the tree, decision 0002).

## Considered options

1. **Funding asks Participation** — through its public interface, inside the pledge's transaction.
2. **The API block passes the role in** — the route reads it from Participation and hands it to Funding.
3. **Funding keeps a copy of the roles** — updated when members join or leave.

## Decision outcome

**Chosen:** Option 1. Funding checks all conditions in one place and depends on no caller for a permission around financial data. The read shares the pledge's transaction, which [ADR 0005](./0005-run-pledge-transactions-at-serializable-isolation.md) needs. Option 3 also conflicts with the tree's rule that data another module holds comes through that module's interface.

## Consequences

**Positive**
- A mistake in a route cannot skip the check.
- One use case can answer with all missing conditions.
- It follows the tree, which `CLAUDE.md` names as the source of the conventions.

**Negative**
- Funding depends on three modules, and none of the three interfaces exists yet.
- `ARCHITECTURE.md` and `docs/bc-map.md` must be corrected, or a review will reject the code.

**Neutral**
- Participation does not learn about Funding, so no cycle forms.

## Links

- PRD: [PRD](../PRD.md) AC-01, AC-16, AC-22
- SAD: [sad.md](../sad.md) §4, §5, §11
- Tree: [building block view](../../../../../re_set_kb/arch/05-building-block-view.md)
- Related ADR: [0001](./0001-coordinate-pledge-withdrawal-in-the-api-block.md)
