---
status: Approved
owner: "Igor Roid"
reviewers: ["Tech Lead", "Security Lead"]
updated_at: "2026-12-28"
feature_size: "M"
stage: "03"
ticket: "none (roadmap step 7)"
---

# PRD — investor-pledges

> **Inputs (required):** [idea-brief](./idea-brief.md) · [CONTEXT](./CONTEXT.md)
> **Reference module:** N/A — green-field mode; the Funding module is empty.
> **External context channels used:** Project docs in the AI context repo: [portal idea brief](../../../../re_set_kb/intents/0001-build-a-portal/idea-brief.md), [Originator decisions](../../../../re_set_kb/sources/originator-decisions-2026-11-18.md), [roadmap](../../../../re_set_kb/roadmap/roadmap.md), and the [architecture tree](../../../../re_set_kb/arch/) (context, constraints, runtime view, access rules, data classification, quality, risks, glossary, decision 0001).

## 1. Context

Members see a project but cannot tell whether anyone is ready to back it with money. Three groups are affected: members, who judge a project by its backing; verified investors, who have nowhere to state what they would invest; and idea owners, who do not know whom to talk to about a deal. This problem is an assumption. The portal has not launched and no possible member has been asked yet (§8).

Investment is the point of the portal; without it, the portal is a catalogue of ideas. There is no external deadline. The feature is roadmap step 7. It needs project pages with the funding ask (step 3), investor verification (step 4), project stages (step 5) and joining a project (step 6) to exist first, and it comes before idea owners conclude or reject pledges (step 10).

The brief recommends Approach C, live progress toward the ask. The author has since dropped the live updates, so what this PRD commits to is in effect the brief's parked Approach A, one pledge and one total, plus two parts of C: the funding coverage and the date the total last changed. Verified investors state, change or withdraw one amount per project. Members see the pledged total against the funding ask, with the funding coverage and the date the total last changed. The figures are current when the page loads and do not move while someone is watching.

Decisions taken in this PRD that depart from an earlier document:

- Decision override: totals update when a page loads, not live — rationale: the author chose it on 2026-12-28. It matches the portal's accepted architecture and gives up the live movement the brief and the roadmap promise.
- Decision override: the exact pledged total is shown from the first pledge, so an individual amount can be worked out in two ways: from the total itself when a project has one or two investors, and by comparing the total before and after a change with any number of investors. The second way does not show whose pledge it was — rationale: the author accepts both as a small trade-off. It is an exception to the portal constraint that only the idea owner and the investor see an amount.
- Decision: the idea owner states the funding ask in USD or EUR, and every pledge on the project uses that currency. The currency is fixed as soon as the project is published — rationale: the author's choice; totals then add up without exchange rates.
- Decision: every project has a funding ask from its creation on. The idea owner may change its amount, also to less than the pledged total, but can never remove it — rationale: the author's choice on 2026-12-28, made during architecture design; a project without expected funding does not exist on the portal.
- Decision: an idea owner who is a verified investor may pledge on their own project — rationale: the author's choice. Members cannot tell such a pledge from outside backing, so KPI-1 and KPI-3 in §7 leave it out.
- Decision: a pledge has no upper limit — rationale: the author's choice. A mistyped amount stays in the total until its investor corrects it.
- Decision: a new pledge is accepted only while the project is in the funding stage (the stages are idea, funding, prep, implementation and live) — rationale: the author's choice. Standing pledges stay in the total when the stage changes, and their investors can still change or withdraw them.

## 2. Goals

- A verified investor can state, change and take back what they are ready to invest in a project, without moving money.
- A member can judge a project by its backing, from the pledged total set against the funding ask.
- The pledged total counts only pledges from investors who are still verified and still in the project.

## 3. Non-goals

- Moving money or handling contracts — both happen off the portal, by the portal's founding constraint.
- Concluding or rejecting a pledge, and showing the concluded total — these are roadmap step 10 and need pledges to exist first.
- Reversing a concluded pledge — this is roadmap step 11, which is not specified yet.
- Stating or changing the funding ask and its currency — project pages (roadmap step 3) provide this. This feature reads the ask and shows figures against it. Step 3 must make the ask mandatory and above zero from the project's creation on, refuse to remove it, and carry the currency rule in AC-19.
- Verifying investors, moving a project through its stages and joining a project — these are roadmap steps 4, 5 and 6; this feature uses their results.
- Backer count, pledge history and reminders — the brief parked them, because such signals say little while backers are few.

## 4. User stories

### US-01: Pledge an amount

**As a** verified investor
**I want** to state how much I am ready to invest in a project
**So that** its idea owner and members see real interest

### US-02: Change my pledge

**As an** investor
**I want** to change the amount I pledged
**So that** it matches what I am ready to invest now

### US-03: Take back my pledge

**As an** investor
**I want** to withdraw my pledge without giving a reason
**So that** I am not counted as backing a project I no longer back

### US-04: See how far a project is backed

**As a** member
**I want** to see the pledged total beside the funding ask, with the funding coverage and the date the total last changed
**So that** I can judge whether the project has backing

### US-05: Review pledges on my project

**As an** idea owner
**I want** to see who pledged and how much
**So that** I know whom to talk to about a deal

### US-06: Learn what I need before pledging

**As a** member
**I want** to know what is missing before I can pledge
**So that** I can complete it

### US-07: Stop counting unverified backers

**As an** administrator
**I want** an investor's pledges to stop counting when I remove their verification
**So that** a fake profile does not inflate totals

### US-08: Know where funding figures are

**As a** visitor
**I want** to be told that members can see funding figures
**So that** I know signing in will show them

## 5. Acceptance criteria

### AC-01 (US-01) — happy path

**Given** a verified investor who joined a project as an investor and has no standing pledge on it, and the project is in the funding stage and has a funding ask in EUR
**When** they pledge 5,000 and confirm
**Then** the system records a pledge of 5,000 EUR, confirms it, shows the investor their own pledge, and says it is non-binding and moves no money; the pledged total includes it the next time the project page loads

### AC-02 (US-01, US-02) — error

**Given** an investor who is making or changing a pledge
**When** they enter an amount that is empty, zero, negative, not a number, or not a whole number
**Then** the system does not save it, keeps any earlier pledge unchanged, and shows that the amount must be a whole number of at least 1 in the project's currency

### AC-03 (US-01) — domain invariant

**Given** an investor who has a standing pledge on a project
**When** they try to make a second pledge on the same project
**Then** the system blocks it, explains that an investor holds one pledge per project, and offers to change the existing one

### AC-04 — withdrawn

Withdrawn on 2026-12-28: it covered a project without a funding ask, which cannot exist (§1). The number is not reused.

### AC-05 (US-01) — happy path, own project

**Given** an idea owner who is a verified investor and joined their own project as an investor, and the project is in the funding stage and has a funding ask
**When** they pledge an amount on it
**Then** the system records the pledge and counts it in the pledged total like any other

### AC-06 (US-02) — happy path

**Given** an investor with a standing pledge of 5,000 on a project
**When** they change it to 8,000 and confirm
**Then** the system records 8,000 in place of 5,000 and confirms it; the next time the project page loads, the pledged total is 3,000 higher and its last-changed date is the date of this change

### AC-07 (US-02, US-03) — domain invariant, concurrent change

**Given** an investor who has the same pledge open in two windows, and the pledge has since been changed or withdrawn outside the second window
**When** they change or withdraw it in the second window, which still shows the old state
**Then** the system refuses the outdated action, and shows the pledge as it is now: the current amount, on which the investor can act again, or that it is withdrawn; an outdated change never brings a withdrawn pledge back

### AC-08 (US-03) — happy path

**Given** an investor with a standing pledge on a project
**When** they withdraw it
**Then** the system asks for no reason, marks the pledge withdrawn and confirms it; the pledged total excludes it the next time the project page loads, and the investor may pledge on the project again while it is in the funding stage

### AC-09 (US-03) — cross-context

**Given** an investor with a standing pledge on a project
**When** they leave the project, or switch from investor to another role on it
**Then** the pledge becomes a withdrawn pledge and the pledged total excludes it the next time the project page loads; the investor sees their pledge marked withdrawn, with the date and the cause; rejoining as an investor does not bring it back

### AC-10 (US-04) — happy path

**Given** a project with a funding ask and at least one standing pledge
**When** a member opens its page
**Then** they see the exact pledged total, the funding ask, the funding coverage as a percentage and the date the total last changed, with a note beside the total that pledges are non-binding and are not money raised; a coverage above 100% is shown as it is; coverage is rounded down to one decimal place, and a coverage above 0% but below 0.1% is shown as "<0.1%"

### AC-11 (US-04) — happy path, no standing pledges

**Given** a project with a funding ask and no standing pledge, because none was made or all were withdrawn
**When** a member opens its page
**Then** they see a pledged total of 0 and a funding coverage of 0% beside the funding ask, with the note that pledges are non-binding and are not money raised; a last-changed date appears only if the total has changed before

### AC-12 (US-04) — cross-context

**Given** a project with a pledged total of 10,000 and a funding ask of 50,000
**When** the idea owner changes the funding ask to 40,000
**Then** members see a funding coverage of 25% instead of 20% the next time the page loads, while the pledged total and its last-changed date stay the same

### AC-13 (US-05) — happy path

**Given** an idea owner whose project has standing and withdrawn pledges
**When** they open the project's list of pledges
**Then** they see one row per investor with the display name, the amount and the date of the last change; a withdrawn pledge shows its last amount, the label "withdrawn" and the withdrawal date, without the cause; a new pledge by the same investor replaces that row

### AC-14 (US-05) — authorization

**Given** a member who is not the idea owner of a project, including one of its investors
**When** they try to see the project's list of pledges, or to change or withdraw another investor's pledge
**Then** the system refuses, leaves every pledge unchanged, and explains that only the idea owner sees individual pledges and only its investor can change or withdraw one; the member still sees the pledged total, and an investor still sees their own pledge

### AC-15 (US-06) — cross-context

**Given** a member who is not a verified investor
**When** they want to pledge on a project
**Then** the system does not accept a pledge and tells them that an administrator must approve their investor verification first; if they have already asked for it, the system says that approval is pending

### AC-16 (US-06) — cross-context

**Given** a verified investor who has not joined the project as an investor
**When** they want to pledge on it
**Then** the system does not accept a pledge and tells them to join the project as an investor first

### AC-17 (US-07) — cross-context

**Given** a verified investor with standing pledges on two projects
**When** an administrator removes their verification
**Then** both pledges become withdrawn pledges and each project's pledged total excludes them the next time its page loads; the investor sees each pledge marked withdrawn, with the date and the cause; regaining verification does not bring them back

### AC-18 (US-08) — authorization

**Given** a visitor and a project with a funding ask
**When** the visitor opens its page
**Then** they see no funding ask, pledged total, funding coverage or individual pledge, and one line says that members can see the funding figures after signing in

### AC-19 (US-01, US-04) — cross-context

**Given** a published project with a funding ask in EUR, with or without pledges
**When** its idea owner tries to change the currency to USD
**Then** the system keeps EUR and explains that the currency is fixed once a project is published; the idea owner can still change the amount, and pledges and totals stay in EUR

### AC-20 — withdrawn

Withdrawn on 2026-12-28: it covered a project without a funding ask, which cannot exist (§1). The number is not reused.

### AC-21 (US-01, US-02, US-03, US-06) — cross-context, project stage

**Given** a project with a funding ask that is not in the funding stage
**When** a verified investor who joined it as an investor and has no standing pledge wants to pledge
**Then** the system does not accept a pledge and explains that new pledges are accepted only in the funding stage; pledges already standing still count in the pledged total, and their investors can still change or withdraw them

### AC-22 (US-06) — several conditions missing

**Given** a member who lacks more than one condition for pledging, such as investor verification, joining as an investor or the funding stage
**When** they want to pledge
**Then** the system does not accept a pledge and names every missing condition at once

### AC-23 (US-01, US-02, US-03) — error, too many changes

**Given** an investor who has made or changed pledges 10 times within the last minute, counted across all projects and only where the system accepted the action
**When** they try to make or change another pledge
**Then** the system refuses, leaves every pledge unchanged and asks them to wait; withdrawing a pledge is never refused for this reason and does not count toward the limit

### AC-24 (US-02) — unchanged amount

**Given** an investor with a standing pledge of 5,000
**When** they confirm a change to the same 5,000
**Then** the system records no change, and neither the total's last-changed date nor the pledge's own date moves

## 6. Non-functional requirements

The portal has no quality targets of its own yet. The numbers below are proposals for a pilot of about 100 members on one host. Both latency targets must hold while the load test runs at the throughput target, with 90% of requests reading figures or lists and 10% making, changing or withdrawing pledges.

| Aspect | Target | Measurement |
|---|---|---|
| Latency p95, making, changing or withdrawing a pledge | ≤ 500 ms | request duration in the portal's request log during the load test |
| Latency p95, loading the funding figures or the idea owner's list | ≤ 300 ms | request duration in the portal's request log during the load test |
| Throughput | ≥ 10 requests per second per instance | load test before release, with the request mix above |
| Availability | 99.0% per month | external health probe once a minute (to be set up) |
| Accuracy | 100% of pledged totals equal the sum of the project's standing pledges | daily comparison, 0 mismatches |
| Freshness | 100% of page loads that start after a confirmed change show it | automated functional tests |
| Confidentiality | 0 individual amounts in logs, and 0 shown as such to anyone but the idea owner and that investor | log scan and access tests on every change |

## 6.1 Security / privacy

- **Data classification:** confidential. A pledge links a member to an amount of money. The totals are for members only.
- **Personal data touched:** the pledge amount and the investor who made it (financial intent, high sensitivity), and the investor's display name in the idea owner's list (low sensitivity).
- **AuthZ/AuthN impact:** new checks for who may pledge (a verified investor who joined the project as an investor, while it is in the funding stage), who may change or withdraw a pledge (only its investor), who may see individual pledges (the idea owner, and each investor their own), and who may see totals (members). Sign-in does not change.
- **Abuse cases:**
  - A member tries to see or change another investor's pledge: refused, because amounts are private to the idea owner and that investor.
  - A visitor looks for funding figures: none are given, only the sign-in line.
  - A member works out an amount from the total when a project has one or two investors, or by comparing the total before and after a change: accepted by the author (§1).
  - An investor changes a pledge repeatedly to disturb the total: at most 10 accepted pledges or changes per minute per investor across all projects; further ones are refused with a request to wait, and withdrawing is always allowed (AC-23).
  - A fake or careless investor inflates a total: the non-binding note stands beside every total, and removing the investor's verification withdraws their pledges. Until step 10 the idea owner cannot reject a pledge.
- **Security review:** Required. The feature is size M, stores confidential financial intent and adds an access boundary around individual pledges.

## 7. Metrics / KPIs

All targets are proposals; nothing has been measured. KPI-1 and KPI-3 leave out pledges an idea owner makes on their own project. Their 90 days run from the day the project opened for pledges: the first day it was both published and in the funding stage.

- **KPI-1: Median funding coverage per project** — baseline: 0%, target: 10% at 90 days after the project opened for pledges. This is the brief's target for a total that does not update live.
- **KPI-2: Verified investors who pledge** — baseline: 0%, target: ≥ 40% make at least one pledge within 30 days of approval.
- **KPI-3: Projects with outside backing** — baseline: 0%, target: ≥ 50% of projects that opened for pledges receive at least one pledge within 90 days of opening.
- **KPI-4: Pledges lost to removed verification (guardrail)** — baseline: 0%, target: ≤ 5% of all pledges made within 90 days of launch. Counting this needs the cause of each withdrawal to be recorded, although the idea owner does not see it.

## 8. Open questions

- [ ] Do members want this? Talk to several before building. Default now: treat the problem in §1 as an assumption. — owner: Igor Roid, due: before `/sdlc:implement-tasks`
- [ ] Is a public total acceptable legally in the countries served? Default now: show it to members with the non-binding note. — owner: Igor Roid, due: before launch
- [ ] Will roadmap step 4 let an administrator remove a verification, not only approve one? US-07 depends on it. Default now: yes. — owner: Igor Roid, due: before step 4 is planned
- [ ] Will roadmap step 6 let an idea owner join their own project as an investor, and let an investor leave a project? AC-05 and AC-09 depend on it. Default now: yes to both. — owner: Igor Roid, due: before step 6 is planned
- [x] May an idea owner remove the funding ask once pledges exist? Resolved 2026-12-28: no, never. Every project always has an ask (§1). — owner: Igor Roid
- [x] From when do the KPI periods run, now that pledging opens only in the funding stage? Resolved 2026-12-28: from the day the project opened for pledges (§7). — owner: Igor Roid
