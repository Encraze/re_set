---
status: Draft
owner: "Igor Roid"
reviewers: ["Tech Lead", "Security Lead"]
updated_at: "2026-12-28"
feature_size: M
stage: "04-05"
ticket: "none (roadmap step 7)"
target_surfaces: [backend-service, web-frontend]
---

# Software Architecture Document — investor-pledges

> **Inputs:** [PRD](./PRD.md) · [CONTEXT](./CONTEXT.md) · the portal's [architecture tree](../../../../re_set_kb/arch/) (the arc42 document of the whole system, called "the tree" below).
> This document covers one feature. Where it says nothing, the tree applies.

## 1. Introduction and goals

**Intent.** A verified investor states, changes and takes back one amount per project that they are ready to invest, and no money moves. A member judges the project by the pledged total set against the funding ask. The idea owner sees who pledged and how much. The pledged total counts only pledges of investors who are still verified and still in the project.

**Top-3 quality goals (full scenarios in §10):**

1. **Confidentiality of amounts.** An individual amount reaches only the idea owner and the investor who made the pledge, and never a log.
2. **Accuracy and freshness of the total.** The pledged total always equals the sum of the standing pledges, on the first page load after a change.
3. **Latency.** Pledging and reading figures stay fast at the pilot's load.

**Stakeholders.**

| Role | Interest | Sign-off owner? |
|---|---|---|
| Verified investor, investor | states, changes and takes back a pledge; sees only their own | No |
| Member | judges a project by its backing | No |
| Idea owner | sees who pledged and how much | No |
| Administrator | removes a verification and trusts that the pledges stop counting | No |
| Visitor | learns that members can see funding figures | No |
| Tech Lead | approves this document | Yes |
| Security Lead | reviews the access boundary around individual pledges (PRD §6.1) | Yes |

**Decision overrides:**

- Decision override: the API block coordinates two modules when a verification is removed or an investor leaves, and opens the transaction for it — rationale: the author's choice on 2026-12-28 ([ADR 0001](./adr/0001-coordinate-pledge-withdrawal-in-the-api-block.md)). It is an exception to three rules of the tree: the API block decides nothing, a transaction is opened in a module's application layer, and modules pass each other only ids and plain data. Here a module also accepts a transaction that another part opened, and so do the reads Funding makes in other modules.

## 2. Constraints

**Technical.**
- Python 3.13, FastAPI 0.164, SQLAlchemy 2.0.58 with psycopg 3.3, Alembic 1.20, as `uv.lock` pins them.
- Vue 3.5 single-page client in TypeScript 5.9, built by Vite 6, with Vue Router and no component library.
- PostgreSQL 17.6, one database with one schema per module; no cache, queue or background worker exists in the stack.
- A modular monolith: one application process, run as one container on one host.
- PostgreSQL generates every id as a random UUID, and a table two writers may update carries a version column.

**Organisational.**
- The brief estimates 4 person-weeks, without roadmap steps 4 and 6.
- There is no deadline (PRD §1).
- Roadmap steps 2 to 6 come first. None is built yet: every module is an empty package today.

**Conventions.**
- [CLAUDE.md](../../../CLAUDE.md) and [ARCHITECTURE.md](../../../ARCHITECTURE.md), with the tree behind them. §11 lists where the two disagree.
- A module raises typed business errors, and one handler in the API block turns them into RFC 9457 problem responses.
- A new tool that the tree does not name needs the author's approval first.

**Regulatory / external.**
- No payment is taken and no contract is formed on the portal. Every total carries the non-binding note.
- Pledge detail is confidential: it links a member to an amount of money. PRD §6.1 requires a security review before release.
- The portal is open worldwide, so pledges count as personal data under laws such as the GDPR. How long they are kept is open (§11).
- Whether a public total is acceptable legally is open in PRD §8, due before launch.

**Product rules this design relies on.**
- Every project has a funding ask above zero from its creation on. The idea owner may change the amount, also to less than the pledged total, but never removes it.
- The currency, USD or EUR, is fixed once the project is published.

## 3. Context and scope

<!-- brownfield: the code is a skeleton (empty modules, health routes, one home screen), read directly together with the tree; docs/architecture-map.md does not exist -->

Members judge a project by whether anyone is ready to back it with money, and idea owners learn whom to talk to about a deal. The portal records the intention and nothing more: the deal and the money stay outside it.

**External systems (in / out):**

| Actor or system | Type | Interaction |
|---|---|---|
| Visitor | Person | opens a project page and sees no figures, only the line that members can see them |
| Member | Person | reads the pledged total, funding ask, funding coverage and last-changed date |
| Verified investor | Person | makes, changes and takes back a pledge, and sees their own |
| Idea owner | Person | reads the list of pledges on their project |
| Administrator | Person | removes an investor's verification |
| Identity provider (Keycloak) | System (external to the application) | signs members in; this feature does not change it |

The feature adds no external system. The trust boundary is the one between the browser and the portal: the client hides what a person may not do, and the server decides.

**C4 Context (L1):**

```mermaid
C4Context
    title Investor pledges - System Context

    Person(visitor, "Visitor", "Browses without signing in")
    Person(member, "Member", "Judges a project by its backing")
    Person(investor, "Verified investor", "States what they are ready to invest")
    System(portal, "re-set portal", "Records pledges and shows funding figures by role, moves no money")
    Person(owner, "Idea owner", "Looks for backers to talk to")
    System_Ext(idp, "Identity provider", "Keycloak, signs members in")
    Person(admin, "Administrator", "Removes an investor's verification")

    Rel(visitor, portal, "Opens a project page", "HTTPS")
    Rel(member, portal, "Reads funding figures", "HTTPS")
    Rel(investor, portal, "Pledges", "HTTPS")
    Rel(owner, portal, "Reads the pledge list", "HTTPS")
    Rel(admin, portal, "Removes a verification", "HTTPS")
    Rel(portal, idp, "Checks the sign-in", "OpenID Connect")

    UpdateRelStyle(visitor, portal, $offsetX="-60", $offsetY="-20")
    UpdateRelStyle(member, portal, $offsetX="10", $offsetY="-10")
    UpdateRelStyle(investor, portal, $offsetX="-25", $offsetY="-25")
    UpdateRelStyle(owner, portal, $offsetX="-70", $offsetY="-20")
    UpdateRelStyle(admin, portal, $offsetX="-60", $offsetY="60")
    UpdateRelStyle(portal, idp, $offsetX="10", $offsetY="0")
    UpdateLayoutConfig($c4ShapeInRow="2", $c4BoundaryInRow="1")
```

## 4. Solution strategy

**Target surface(s):** `[backend-service, web-frontend]`

The API gains funding routes, and the project page gains a funding panel, a pledge form and the idea owner's list. Both surfaces are fixed by the tree's [application stack](../../../../re_set_kb/arch/09-architecture-decisions/0001-application-stack.md), so there is no new decision to record.

**UI architecture (inline, no ADR):** the client stays a single-page application that calls the API on its own origin. The panel, the form and the list are plain Vue components with scoped styles. No state library is added: each view keeps what the API answered when it loaded.

**Top strategic choices (the seeds for ADRs):**

1. **The API block coordinates automatic withdrawal, in one transaction.** When a verification is removed or an investor leaves, the route first asks Funding to withdraw the pledges and then asks Accounts or Participation to change the status. Both steps commit together or not at all, so the total never counts an investor who no longer qualifies. → [ADR 0001](./adr/0001-coordinate-pledge-withdrawal-in-the-api-block.md)
2. **A pledge is a row, with an append-only change journal beside it.** The row holds the current state and, once withdrawn, the date and cause that its investor sees. The journal holds every making, change and withdrawal with its amount, cause and time, which KPI-1, KPI-4 and the limit in AC-23 need. → [ADR 0002](./adr/0002-keep-pledge-rows-with-an-append-only-change-journal.md)
3. **The pledged total is computed on every read.** Nothing stores it, so it cannot drift from the pledges, and no cache can make it stale. → [ADR 0003](./adr/0003-compute-pledged-total-on-read.md)
4. **Funding checks every pledging condition itself.** It reads verification from Accounts, the owner, stage and ask from Projects, and the investor role from Participation. One place can then name every missing condition at once (AC-22). → [ADR 0004](./adr/0004-read-investor-role-through-participation.md)
5. **Pledge changes run at serializable isolation.** PostgreSQL then stops a pledge made at the very moment its investor loses the right to pledge. → [ADR 0005](./adr/0005-run-pledge-transactions-at-serializable-isolation.md)

Choices 1 and 5 depend on each other: serializable isolation closes the gap only because the withdrawal and the status change share one transaction.

## 5. Building block view

Funding is the module that changes most, and it is empty today. Inside it dependencies point inward, as the tree asks of a module with rules worth protecting: `domain` holds the rules, `application` the use cases, `infrastructure` the tables. The API block and the Web client hold no pledge rule. The one exception is the coordination in ADR 0001.

**Internal decomposition:**

```
src/portal/
├── api/                    funding routes, request and answer models; the two coordinated routes
├── db.py                   the engine, plus a helper that runs a serializable transaction and retries it
└── funding/
    ├── __init__.py         the public interface
    ├── domain/             pledge, amount, pledging conditions, funding coverage, typed errors
    ├── application/        make, change, take back, withdraw automatically, read figures, daily check
    └── infrastructure/     tables in the schema `funding`: pledges and the change journal
migrations/versions/        one additive migration for the schema `funding`
web/src/                    funding panel, pledge form and pledge list on the project page
```

**Funding's public interface:**

| Operation | Called by | Rule it enforces |
|---|---|---|
| Make a pledge | API | every pledging condition; one standing pledge per investor and project; the rate limit |
| Change a pledge | API | only its investor; the version they saw; the rate limit |
| Take back a pledge | API | only its investor; the version they saw; never rate-limited |
| Withdraw an investor's pledges, on one project or on all, with the cause | API, in the transactions of ADR 0001 | the caller is an administrator, or the investor who is leaving |
| Read a project's funding figures for the person asking | API | the answer is built for their role; a signed-in person also gets the pledging conditions they miss and their own latest pledge, a withdrawn one with its date and cause (AC-09, AC-17) |
| Read a project's pledges | API | only the idea owner; the withdrawal cause is left out (AC-13) |

**What Funding needs from modules that are not built yet:**

| Module (roadmap step) | Needed |
|---|---|
| Accounts (2, 4) | whether a member is an administrator; verification state: none, pending or approved; display names for a set of members; removing a verification inside a given transaction; the approval date, for KPI-2 |
| Projects (3, 5) | idea owner, stage, funding ask and currency; every change of the ask with its date, kept from the start, for KPI-1; the day the project opened for pledges, for KPI-1 and KPI-3; a mandatory ask; a page answer that leaves the ask out for visitors (AC-18) |
| Participation (6) | the member's role on a project; leaving or switching role inside a given transaction |

Each read these modules offer must accept the caller's open transaction, so that the serializable check covers it.

**C4 Container (L2):**

```mermaid
C4Container
    title Investor pledges - Containers

    Person(person, "Visitor, member, investor, idea owner or administrator")

    Container(web, "Web client", "Vue 3, TypeScript", "Funding panel, pledge form, pledge list")

    Container_Boundary(app, "Portal application") {
        Container(api, "API block", "FastAPI", "Routes, session, problem responses, coordinated withdrawal")
        Container(funding, "Funding", "Python module", "Pledges, change journal, totals, coverage")
        Container(accounts, "Accounts", "Python module", "Members, roles, investor verification")
        Container(participation, "Participation", "Python module", "Who joined and in which role")
        Container(projects, "Projects", "Python module", "Owner, stage, funding ask and currency")
    }

    ContainerDb(db, "PostgreSQL", "PostgreSQL 17.6", "One schema per module")

    Rel(person, web, "Uses", "HTTPS")
    Rel(web, api, "Calls", "JSON over HTTPS")
    Rel(api, funding, "Pledges and figures", "in-process")
    Rel(api, accounts, "Removes a verification", "in-process")
    Rel(api, participation, "Changes role", "in-process")
    Rel(funding, accounts, "Reads verification", "in-process")
    Rel(funding, projects, "Reads stage and ask", "in-process")
    Rel(funding, participation, "Reads role", "in-process")
    Rel(funding, db, "Reads and writes", "SQL")

    UpdateRelStyle(api, funding, $offsetX="-45", $offsetY="-25")
    UpdateRelStyle(api, accounts, $offsetX="-125", $offsetY="0")
    UpdateRelStyle(api, participation, $offsetX="-75", $offsetY="-18")
    UpdateRelStyle(funding, accounts, $offsetX="15", $offsetY="-32")
    UpdateRelStyle(funding, participation, $offsetX="25", $offsetY="0")
    UpdateRelStyle(funding, projects, $offsetX="-75", $offsetY="55")
    UpdateRelStyle(funding, db, $offsetX="60", $offsetY="-40")
    UpdateLayoutConfig($c4ShapeInRow="2", $c4BoundaryInRow="1")
```

Accounts, Projects and Participation also read and write their own schemas; the diagram leaves those lines out. The daily check (§7) is a command in the application's image, not a container.

## 6. Runtime view

The flows below cover every user story and acceptance criterion of the PRD. The table at the end of the section maps them.

### Critical flow 1: an investor makes a pledge

Covers AC-01, AC-03, AC-15, AC-16, AC-21, AC-22, AC-23.

```mermaid
sequenceDiagram
    actor Investor as Verified investor
    participant Web as Web client
    participant API as API block
    participant Funding
    participant Accounts
    participant Projects
    participant Participation
    participant DB as PostgreSQL

    Investor->>Web: enters an amount and confirms
    Web->>API: make a pledge on this project
    API->>API: check session, origin and the shape of the amount
    API->>Funding: make a pledge for this member
    Funding->>DB: open a serializable transaction
    Funding->>Accounts: verification state of this member
    Accounts-->>Funding: approved, pending or none
    Funding->>Projects: stage, ask and currency
    Projects-->>Funding: stage, ask and currency
    Funding->>Participation: role on this project
    Participation-->>Funding: investor, another role or none
    Funding->>DB: standing pledge and changes in the last minute
    DB-->>Funding: found rows
    alt a condition is missing
        Funding-->>API: refused, with every missing condition
        API-->>Web: problem response naming all of them
    else a standing pledge exists
        Funding-->>API: refused, one pledge per project
        API-->>Web: problem response that offers to change it
    else the limit of 10 per minute is reached
        Funding-->>API: refused, too many changes
        API-->>Web: problem response asking to wait
    else all conditions hold
        Funding->>DB: insert the pledge and its journal entry, commit
        DB-->>Funding: committed
        Funding-->>API: the pledge
        API-->>Web: the investor's own pledge
        Web-->>Investor: confirmation with the non-binding note
    end
    Note over Funding,DB: If PostgreSQL reports a conflict, the whole transaction runs again
```

### Critical flow 2: an administrator removes a verification

Covers AC-17; AC-09 is the same flow with Participation in place of Accounts.

```mermaid
sequenceDiagram
    actor Admin as Administrator
    participant Web as Web client
    participant API as API block
    participant Funding
    participant Accounts
    participant DB as PostgreSQL

    Admin->>Web: removes an investor's verification
    Web->>API: remove the verification
    API->>DB: open one serializable transaction
    API->>Funding: withdraw all pledges of this investor, cause is removed verification
    Funding->>Accounts: is the caller an administrator
    Accounts-->>Funding: yes
    Funding->>DB: mark standing pledges withdrawn, add journal entries
    API->>Accounts: remove the verification
    Accounts->>DB: store the new verification state
    alt both steps succeeded
        API->>DB: commit
        API-->>Web: done
        Web-->>Admin: verification removed
    else a step failed
        API->>DB: roll back, pledges and verification stay as they were
        API-->>Web: problem response
        Web-->>Admin: not removed, repeat the action
    end
    Note over API,DB: A pledge made at the same moment conflicts here, and one of the two transactions runs again
```

### Critical flow 3: someone opens a project page

Covers AC-10 to AC-16, AC-18, AC-21, AC-22.

```mermaid
sequenceDiagram
    actor Person as Visitor, member or idea owner
    participant Web as Web client
    participant API as API block
    participant Funding
    participant Accounts
    participant Projects
    participant Participation
    participant DB as PostgreSQL

    Person->>Web: opens a project page
    Web->>API: funding figures of this project
    API->>Funding: figures for this person
    alt not signed in
        Funding-->>API: members only, no figures
        API-->>Web: members only
        Web-->>Person: one line that members can see the figures
    else signed in
        Funding->>Projects: idea owner, stage, ask and currency
        Projects-->>Funding: idea owner, stage, ask and currency
        Funding->>Accounts: verification state of this member
        Accounts-->>Funding: approved, pending or none
        Funding->>Participation: role on this project
        Participation-->>Funding: investor, another role or none
        Funding->>DB: sum of standing pledges, latest change, own pledge
        DB-->>Funding: the figures
        Funding-->>API: total, ask, coverage, date, own pledge, missing conditions
        API-->>Web: the figures, not to be stored by the browser
        Web-->>Person: the figures with the non-binding note
    end
    opt the person is the idea owner and opens the list
        Web->>API: pledges on this project
        API->>Funding: pledges for this person
        Funding->>Projects: is this person the idea owner
        Projects-->>Funding: yes
        Funding->>DB: latest pledge of each investor
        DB-->>Funding: pledges
        Funding->>Accounts: display names of these investors
        Accounts-->>Funding: display names
        Funding-->>API: pledges without the withdrawal cause
        API-->>Web: the list
        Web-->>Person: names, amounts and dates
    end
```

The figures come in a request of their own, separate from the project's content, because Projects may not reach Funding. If the figures fail to load, the rest of the page still shows.

### Critical flow 4: an investor changes their pledge

Covers AC-02, AC-06, AC-07, AC-14, AC-21, AC-23 and AC-24.

```mermaid
sequenceDiagram
    actor Investor
    participant Web as Web client
    participant API as API block
    participant Funding
    participant DB as PostgreSQL

    Note over Investor,Web: Precondition: the page shows the investor's standing pledge, in any project stage
    Investor->>Web: enters a new amount and confirms
    Web->>API: change this pledge, with the amount and the version the investor saw
    API->>API: check session, origin and the shape of the request
    API->>Funding: change this pledge for this member
    Funding->>DB: open a serializable transaction
    Funding->>DB: this pledge, and the investor's changes in the last minute
    DB-->>Funding: found rows
    alt the amount is not a whole number of at least 1
        Funding-->>API: refused, invalid amount
        API-->>Web: problem response naming the field, without the value
        Web-->>Investor: the amount must be a whole number of at least 1 in the project's currency
    else the pledge belongs to another investor
        Funding-->>API: refused, not allowed, logged as a security event
        API-->>Web: problem response, only its investor can change a pledge
    else the pledge was changed or withdrawn since the investor saw it
        Funding-->>API: refused, with the pledge as it is now
        API-->>Web: problem response with the current state
        Web-->>Investor: the current amount to act on again, or that the pledge is withdrawn
    else the amount is the same as before
        Funding-->>API: the pledge, nothing recorded
        API-->>Web: the unchanged pledge
        Web-->>Investor: the pledge with its earlier date
    else the limit of 10 per minute is reached
        Funding-->>API: refused, too many changes
        API-->>Web: problem response asking to wait
    else the change is accepted
        Funding->>DB: store the new amount, version and date, add a journal entry, commit
        Note over Funding,DB: persists the pledge and its journal entry
        DB-->>Funding: committed
        Funding-->>API: the changed pledge
        API-->>Web: the investor's own pledge
        Web-->>Investor: confirmation with the new amount
    end
    Note over Funding,DB: On a conflict the transaction runs again, up to three times in all, then the investor is asked to repeat the action
    Note over Investor,DB: Postcondition: the next page load shows the new total and its new date, a refused or unchanged amount moves neither
```

The stage is not checked here, because AC-21 lets an investor change a standing pledge in any stage. An unchanged amount is recognised before the limit is counted, so confirming the same amount is never refused for too many changes.

### Critical flow 5: an investor takes back their pledge

Covers AC-07, AC-08, AC-14, AC-21 and AC-23.

```mermaid
sequenceDiagram
    actor Investor
    participant Web as Web client
    participant API as API block
    participant Funding
    participant DB as PostgreSQL

    Note over Investor,Web: Precondition: the page shows the investor's standing pledge, in any project stage
    Investor->>Web: takes back the pledge, no reason is asked
    Web->>API: withdraw this pledge, with the version the investor saw
    API->>API: check session, origin and the shape of the request
    API->>Funding: take back this pledge for this member
    Funding->>DB: open a serializable transaction
    Funding->>DB: this pledge
    DB-->>Funding: found row
    alt the pledge belongs to another investor
        Funding-->>API: refused, not allowed, logged as a security event
        API-->>Web: problem response, only its investor can withdraw a pledge
    else the pledge was changed or withdrawn since the investor saw it
        Funding-->>API: refused, with the pledge as it is now
        API-->>Web: problem response with the current state
        Web-->>Investor: the current amount to act on again, or that the pledge is withdrawn
    else the withdrawal is accepted
        Funding->>DB: mark the pledge withdrawn with date and cause, add a journal entry, commit
        Note over Funding,DB: persists the pledge and its journal entry
        DB-->>Funding: committed
        Funding-->>API: the withdrawn pledge
        API-->>Web: the investor's own pledge, withdrawn
        Web-->>Investor: confirmation that the pledge is withdrawn
    end
    Note over Funding,DB: On a conflict the transaction runs again, up to three times in all, then the investor is asked to repeat the action
    Note over Investor,DB: Postcondition: the next page load leaves the pledge out of the total, and the investor may pledge again in the funding stage
```

Funding checks neither the stage nor the limit of 10 per minute here: a withdrawal is never refused for either reason, and its journal entry does not count toward the limit.

### Critical flow 6: an investor leaves a project or switches role

Covers AC-09.

```mermaid
sequenceDiagram
    actor Investor
    participant Web as Web client
    participant API as API block
    participant Funding
    participant Participation
    participant DB as PostgreSQL

    Note over Investor,Web: Precondition: the member joined the project as an investor
    Investor->>Web: leaves the project, or picks another role on it
    Web->>API: leave, or switch to this role
    API->>API: check session, origin and the shape of the request
    API->>DB: open one serializable transaction
    API->>Funding: withdraw this investor's pledge on this project, with the cause
    Funding->>Funding: check that the caller is this investor
    opt a standing pledge exists
        Funding->>DB: mark it withdrawn with date and cause, add a journal entry
        Note over Funding,DB: persists the pledge and its journal entry
    end
    Funding-->>API: done
    API->>Participation: end the participation, or change the role
    Participation->>DB: store the new state
    Note over Participation,DB: persists the participation
    alt both steps succeeded
        API->>DB: commit
        API-->>Web: done
        Web-->>Investor: the investor has left, or has the new role
    else a step failed
        API->>DB: roll back, pledge and role stay as they were
        API-->>Web: problem response
        Web-->>Investor: nothing changed, repeat the action
    end
    Note over API,DB: On a conflict the whole transaction runs again, up to three times in all, then it counts as failed
    Note over Investor,DB: Postcondition: the next page load leaves the pledge out of the total and shows the investor the withdrawn pledge with date and cause. Rejoining does not bring it back
```

### Critical flow 7: someone asks for a project's list of pledges

Covers AC-13 and AC-14. Flow 3 shows the same request made by the idea owner from the project page; this flow adds the refusals and the content of the list.

```mermaid
sequenceDiagram
    actor Person as Idea owner, or anyone else
    participant Web as Web client
    participant API as API block
    participant Funding
    participant Projects
    participant Accounts
    participant DB as PostgreSQL

    Person->>Web: opens the list of pledges
    Web->>API: pledges on this project
    API->>API: check session
    API->>Funding: pledges for this person
    alt not signed in
        Funding-->>API: refused, sign-in needed
        API-->>Web: problem response without any pledge
    else signed in
        Funding->>Projects: idea owner of this project
        Projects-->>Funding: idea owner
        alt the person is not the idea owner
            Funding-->>API: refused, not allowed, logged as a security event
            API-->>Web: problem response without any pledge
            Web-->>Person: only the idea owner sees individual pledges
        else the person is the idea owner
            Funding->>DB: latest pledge of each investor on this project
            DB-->>Funding: standing and withdrawn pledges
            Funding->>Accounts: display names of these investors
            Accounts-->>Funding: display names
            Funding-->>API: one row per investor, without the withdrawal cause
            API-->>Web: the list, not to be stored by the browser
            Web-->>Person: name, amount and last change, a withdrawn pledge with its label and withdrawal date
        end
    end
    Note over Person,DB: Postcondition: no pledge has changed. A refused member still sees the total, and an investor their own pledge, through flow 3
```

### Critical flow 8: the idea owner changes the funding ask

Covers AC-12 and AC-19. Projects owns the ask, so roadmap step 3 builds the first half; Funding only reads the result.

```mermaid
sequenceDiagram
    actor Person as Idea owner, then any member
    participant Web as Web client
    participant API as API block
    participant Projects
    participant Funding
    participant DB as PostgreSQL

    Note over Person,Web: Precondition: a published project with an ask in EUR, with or without pledges
    Person->>Web: edits the funding ask
    Web->>API: change the ask of this project
    API->>Projects: change the ask for this member
    Projects->>DB: this project
    DB-->>Projects: current ask, currency and publication
    alt the request changes the currency
        Projects-->>API: refused, the currency is fixed once a project is published
        API-->>Web: problem response
        Web-->>Person: the currency stays EUR, the amount can still be changed
    else the request changes only the amount
        Projects->>DB: store the new ask and the change with its date
        Note over Projects,DB: persists the project's ask and the history of its changes
        DB-->>Projects: committed
        Projects-->>API: the new ask
        API-->>Web: the changed project
        Web-->>Person: the new ask
    end
    Note over Person,DB: Later, a member loads the project page (flow 3, shortened here)
    Web->>API: funding figures of this project
    API->>Funding: figures for this member
    Funding->>Projects: idea owner, stage, ask and currency
    Projects-->>Funding: idea owner, stage, ask and currency
    Funding->>DB: sum of standing pledges and latest change
    DB-->>Funding: same total and date as before
    Funding-->>API: coverage computed from the ask as it is now
    API-->>Web: the figures
    Web-->>Person: new coverage, same total and same last-changed date
```

### Coverage: US/AC → flows

| ID | Realized by (§6 heading) | How | Note |
|---|---|---|---|
| US-01 | Critical flow 1: an investor makes a pledge | flow |  |
| US-02 | Critical flow 4: an investor changes their pledge | flow |  |
| US-03 | Critical flow 5: an investor takes back their pledge<br>Critical flow 6: an investor leaves a project or switches role | flow |  |
| US-04 | Critical flow 3: someone opens a project page<br>Critical flow 8: the idea owner changes the funding ask | flow |  |
| US-05 | Critical flow 7: someone asks for a project's list of pledges<br>Critical flow 3: someone opens a project page | flow |  |
| US-06 | Critical flow 1: an investor makes a pledge<br>Critical flow 3: someone opens a project page | flow |  |
| US-07 | Critical flow 2: an administrator removes a verification | flow |  |
| US-08 | Critical flow 3: someone opens a project page | flow |  |
| AC-01 | Critical flow 1: an investor makes a pledge | flow |  |
| AC-02 | Critical flow 4: an investor changes their pledge | branch | `alt the amount is not a whole number of at least 1`; making a pledge (flow 1) refuses such an amount the same way |
| AC-03 | Critical flow 1: an investor makes a pledge | branch | `else a standing pledge exists` |
| AC-04 | — | N/A | withdrawn in the PRD on 2026-12-28 |
| AC-05 | Critical flow 1: an investor makes a pledge | flow | the idea owner meets the same conditions as any investor |
| AC-06 | Critical flow 4: an investor changes their pledge | flow |  |
| AC-07 | Critical flow 4: an investor changes their pledge<br>Critical flow 5: an investor takes back their pledge | branch | `else the pledge was changed or withdrawn since the investor saw it` |
| AC-08 | Critical flow 5: an investor takes back their pledge | flow |  |
| AC-09 | Critical flow 6: an investor leaves a project or switches role | flow | the investor then sees the withdrawn pledge through flow 3 |
| AC-10 | Critical flow 3: someone opens a project page | flow | `else signed in` |
| AC-11 | Critical flow 3: someone opens a project page | flow | `else signed in`, with a sum of 0 |
| AC-12 | Critical flow 8: the idea owner changes the funding ask | flow |  |
| AC-13 | Critical flow 7: someone asks for a project's list of pledges | flow |  |
| AC-14 | Critical flow 7: someone asks for a project's list of pledges<br>Critical flow 4: an investor changes their pledge<br>Critical flow 5: an investor takes back their pledge | branch | `alt the person is not the idea owner` for the list; `the pledge belongs to another investor` for a change or withdrawal |
| AC-15 | Critical flow 1: an investor makes a pledge<br>Critical flow 3: someone opens a project page | branch | `alt a condition is missing`; flow 3 tells it beforehand |
| AC-16 | Critical flow 1: an investor makes a pledge<br>Critical flow 3: someone opens a project page | branch | `alt a condition is missing`; flow 3 tells it beforehand |
| AC-17 | Critical flow 2: an administrator removes a verification | flow | the investor then sees the withdrawn pledges through flow 3 |
| AC-18 | Critical flow 3: someone opens a project page | branch | `alt not signed in` |
| AC-19 | Critical flow 8: the idea owner changes the funding ask | branch | `alt the request changes the currency` |
| AC-20 | — | N/A | withdrawn in the PRD on 2026-12-28 |
| AC-21 | Critical flow 1: an investor makes a pledge<br>Critical flow 4: an investor changes their pledge<br>Critical flow 5: an investor takes back their pledge | branch | `alt a condition is missing` for a new pledge; flows 4 and 5 do not check the stage |
| AC-22 | Critical flow 1: an investor makes a pledge<br>Critical flow 3: someone opens a project page | branch | `alt a condition is missing`, naming all of them |
| AC-23 | Critical flow 1: an investor makes a pledge<br>Critical flow 4: an investor changes their pledge<br>Critical flow 5: an investor takes back their pledge | branch | `else the limit of 10 per minute is reached`; flow 5 has no limit |
| AC-24 | Critical flow 4: an investor changes their pledge | branch | `else the amount is the same as before` |

Coverage: 8/8 user stories · 24/24 ACs — 2 non-runtime N/A.

**Flags:**
- No participant is new: every one is declared in §5.
- No flow needs a new ADR. Flow 4 settles one point the PRD leaves open: an unchanged amount is recognised before the limit of 10 per minute is counted.
- Roadmap step 3 (Projects) builds the ask and currency change in flow 8. It must also refuse to remove the ask or set it to zero (§2), which no criterion here covers.

## 7. Deployment view

The feature runs in the existing application container on the one production host and adds no container, port or secret. The release applies one additive migration, the schema `funding`, before the new application container takes traffic.

One scheduled task is new. Once a day the host's scheduler starts the **daily check**, a command in the application's image. It compares each project's pledged total with the total derived from the change journal, and lists standing pledges whose investor is no longer verified or no longer an investor on the project. It prints counts and ids, never amounts, and exits with an error when it finds anything. The host itself is not built yet (GAP-0002 in the tree), so the schedule belongs to that work.

**Monitoring:**
- Request duration by route, from the request log line that every request already leaves.
- Serializable transactions that ran again, and those that gave up, one log line each without amounts.
- Result of the daily check, one log line. Nobody is paged: the tree has no alerting, so an administrator has to read the log.
- An external probe of `/api/health` once a minute, for the availability target. It does not exist yet.

**Scaling thresholds:**
- With about 100 members, a project holds at most about 100 standing pledges, and summing them through an index is cheap.
- Revisit ADR 0003 when reading the figures passes 300 ms at p95, or when totals have to appear in the list of projects.

## 8. Crosscutting concepts

The tree's concepts apply as they stand. The table gives what this feature adds.

| Concept | Convention for this feature | Where defined |
|---|---|---|
| Authorisation | Funding decides before every read and change: visitor, member, the pledge's investor, idea owner or administrator. It refuses by default. Refused permissions are logged as security events. | [tree](../../../../re_set_kb/arch/08-crosscutting-concepts/authentication-and-authorisation.md) and here |
| Logging | No amount in any line. Three leaks need closing: the engine in `src/portal/db.py` must hide statement parameters; an unexpected database error is logged by its code and constraint name only, because PostgreSQL's detail text can quote the row; PostgreSQL's own log must leave that detail out. | [tree](../../../../re_set_kb/arch/08-crosscutting-concepts/logging.md) and here |
| Errors | Typed errors from Funding: conditions missing (all of them), pledge exists, pledge changed meanwhile (with its current state), too many changes, not allowed. A validation error names the field and never repeats the value. | [tree](../../../../re_set_kb/arch/08-crosscutting-concepts/error-handling.md) and here |
| Amounts | Whole numbers, stored in a numeric column without a fraction. They cross the API as strings of digits, because JavaScript loses precision on very large numbers. Each pledge row also stores its currency. | here |
| Funding coverage | Funding computes it with integer arithmetic, rounds down to one decimal place and marks a value above 0% but below 0.1%. The client only shows it. | here, AC-10 |
| Concurrency | A change or withdrawal names the pledge and the version the investor saw (AC-07). A partial unique index allows one standing pledge per investor and project (AC-03). | [tree](../../../../re_set_kb/arch/08-crosscutting-concepts/persistence.md), ADR 0005 |
| Transactions | Every Funding change runs at serializable isolation through one shared helper, which tries up to three times and then asks the person to repeat the action. | ADR 0005 |
| Rate limit | Accepted makings and changes of the last minute are counted in the change journal, inside the same transaction. An unchanged amount writes no entry, so it does not count (AC-24). | here, AC-23 |
| Caching | None. Answers with figures tell the browser not to store them. | ADR 0003 |
| Events | None. The bounded context map's `PledgeMade` stays a name for a journal entry; nothing is published. | ADR 0001 |
| ID strategy | Random UUIDs from PostgreSQL. | [tree](../../../../re_set_kb/arch/08-crosscutting-concepts/persistence.md) |
| Internationalisation | English only. | [tree](../../../../re_set_kb/arch/02-constraints.md) |

## 9. Architecture decisions

| # | Title | Status | Section |
|---|---|---|---|
| [0001](./adr/0001-coordinate-pledge-withdrawal-in-the-api-block.md) | Coordinate pledge withdrawal in the API block, in one transaction | Accepted | §4 |
| [0002](./adr/0002-keep-pledge-rows-with-an-append-only-change-journal.md) | Keep pledge rows with an append-only change journal | Accepted | §4 |
| [0003](./adr/0003-compute-pledged-total-on-read.md) | Compute the pledged total on read | Accepted | §4 |
| [0004](./adr/0004-read-investor-role-through-participation.md) | Read the investor role through Participation | Accepted | §4 |
| [0005](./adr/0005-run-pledge-transactions-at-serializable-isolation.md) | Run pledge transactions at serializable isolation | Accepted | §4 |

ADR files live under `docs/features/investor-pledges/adr/`. The system-wide records are in the [tree](../../../../re_set_kb/arch/09-architecture-decisions/README.md) and have their own numbering.

## 10. Quality requirements

The numbers are quoted from PRD §6, which calls them proposals for the pilot.

**QG-1. Confidentiality of amounts**
- **When:** anyone reads a project page, asks for its list of pledges, or causes an error while pledging.
- **Then:** 0 individual amounts in logs, and 0 shown as such to anyone but the idea owner and that investor.
- **How verify:** on every change, functional tests for AC-13, AC-14 and AC-18 (`sh scripts/functional.sh`) request the figures and the list as a visitor, a member, another investor, the investor and the idea owner. A test then pledges a recognisable amount, forces a validation error and a database error, and searches the logs of every container for that amount.

**QG-2. Accuracy and freshness of the total**
- **When:** a pledge is made, changed or withdrawn, including automatically and while another change to the same investor is running.
- **Then:** 100% of pledged totals equal the sum of the project's standing pledges, and 100% of page loads that start after a confirmed change show it.
- **How verify:** the daily check (§7) reports 0 mismatches. Functional tests for AC-06, AC-08, AC-09 and AC-17 load the page after each change. An integration test against PostgreSQL runs a pledge and the removal of the same investor's verification at the same time, repeatedly, and expects no standing pledge afterwards.

**QG-3. Latency**
- **When:** the load test runs at ≥ 10 requests per second per instance, with 90% of requests reading figures or lists and 10% making, changing or withdrawing pledges.
- **Then:** p95 is ≤ 500 ms for making, changing or withdrawing a pledge, and ≤ 300 ms for loading the funding figures or the idea owner's list.
- **How verify:** a load test before release, with durations read from the portal's request log. Its tool is open (§11).

**Also required:** availability of 99.0% per month, measured by an external health probe once a minute.

## 11. Risks and technical debt

| Risk / debt | Severity | Mitigation | Owner |
|---|---|---|---|
| Roadmap steps 2 to 6 are not built. The interfaces in §5 are assumptions, including that step 4 can remove a verification and that step 6 lets an idea owner join their own project and an investor leave (PRD §8). | High | Hand the table in §5 to the planning of each step; re-check it before `/sdlc:break-tasks` | Igor Roid |
| The rule "removing a verification withdraws the pledges" lives in two API routes. A new route or script that changes a verification or role without calling Funding leaves pledges counted. | Medium | Functional tests for AC-09 and AC-17; the daily check lists such pledges | Tech Lead |
| Serializable isolation protects only if every transaction that takes part uses it. One that forgets loses the protection without any error. | Medium | One shared helper for all of them; the concurrency test in QG-2 | Tech Lead |
| The documents disagree. `ARCHITECTURE.md` and `docs/bc-map.md` do not let Funding reach Participation, while the tree does (ADR 0004). The tree does not know the exceptions for the API block and for transactions shared between modules (ADR 0001). | Medium | Correct both before `/sdlc:implement-tasks`; reviews enforce these rules | Igor Roid |
| An amount can reach a log through a database error. `src/portal/db.py` does not hide parameters today. | Medium | The three measures in §8 are in the first Funding task; the log search in QG-1 | Tech Lead |
| The daily check and the availability probe need a host and alerting that do not exist (GAP-0002). | Medium | Add the schedule and the probe to the work on the release script | Igor Roid |
| No database backup is taken (tree, decision 0005), so a lost disk loses every pledge and the journal. | Medium | Accepted for the pilot by the tree; revisit before launch | Igor Roid |
| Open architectural decision: technical limit on the length of an amount | Open question | Resolve before `/sdlc:api-forge`; PRD §1 sets no upper limit, but input validation needs some length, or one request can store a number with thousands of digits | Igor Roid |
| Open architectural decision: load-testing tool | Open question | Resolve before `/sdlc:plan-tests`; a new tool needs the author's approval | Igor Roid |
| Open architectural decision: how long pledges and the change journal are kept, and what happens to them when a member's account is deleted | Open question | Resolve before launch; they are personal data, and deleting rows would change past KPI figures | Igor Roid |

**Accepted debt (acceptable in v1, plan to fix later):**
- A member can work out an individual amount from the total (PRD §1).
- A mistyped amount stays in the total until its investor corrects it (PRD §1).
- `docs/architecture-map.md` does not exist; run `/sdlc:map-architecture` once the modules have code.

## 12. Glossary

Domain terms are quoted in short from [CONTEXT.md](./CONTEXT.md), which wins if they differ.

| Term | Meaning |
|---|---|
| Administrator | A platform role that approves investor verification |
| Funding ask | The amount the project's owner says the project needs |
| Funding coverage | The pledged total as a percentage of the funding ask; it can exceed 100% |
| Idea owner | The member who created a project page and manages it |
| Investor | A member who joined a project to pledge |
| Member | Anyone signed up and signed in |
| Pledge | An amount a verified investor states they are ready to invest in a project; it moves no money |
| Pledged total | The sum of a project's standing pledges |
| Standing pledge | A pledge that currently counts toward the pledged total |
| Verified investor | A member whose investor verification an administrator approved |
| Visitor | Someone browsing without signing in |
| Withdrawn pledge | A pledge that no longer counts, because its investor took it back, lost their verification or left the project |
| Change journal | Technical: the append-only table that records every making, change and withdrawal of a pledge |
| Daily check | Technical: the scheduled command that compares totals with the change journal and looks for pledges that should not stand |
| Pledging conditions | Technical: the investor verification, investor role and funding stage a new pledge needs |
| Serializable isolation | Technical: the strictest PostgreSQL transaction mode, in which concurrent transactions must have the same result as if they ran one after another |
| The tree | The arc42 document of the whole portal, in the AI context repo |
