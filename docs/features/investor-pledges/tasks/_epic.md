# Epic — investor-pledges

> **PRD:** [PRD.md](../PRD.md) · **Design:** [sad.md](../sad.md) · **Data model:** [data-model.md](../data-model.md) · **API:** [openapi.yaml](../contracts/openapi.yaml) · **ADRs:** [adr/](../adr/)

## Goal

A verified investor can pledge, change and take back an amount on a project without moving money. Members judge the project by its pledged total against the funding ask, and that total counts only investors who are still verified and still in the project ([PRD §2](../PRD.md)).

## What can start now

Funding reads from Accounts, Projects and Participation, and roadmap steps 2 to 6, which build them, are not built. The plan is cut along that line:

- **T1 to T9 can start now.** They build and test the whole Funding module, with the other modules faked in tests.
- **T10 to T20 wait.** T10 connects Funding to the real modules. It must not be replaced with stubs.

`implement-tasks` does not know about roadmap steps and would run on into T10. Until the steps are delivered, ask it for T1 to T9 only.

## Scope

- **In:** the Funding module, its migration, five API routes, the withdrawal call in the routes of steps 4 and 6, the figures, form and list on the project page, and their tests.
- **Out:** everything in [PRD §3](../PRD.md). Also the routes that remove a verification, change a role or change the ask (steps 3, 4 and 6), the daily check's schedule and the availability probe (production host, GAP-0002), and KPI reports, which no document specifies yet.

## Before the first task

Igor Roid settles these. The documents named already ask for them.

| What | Asked for in | Due |
|---|---|---|
| Talk to several members about whether they want this | PRD §8 | before `/sdlc:implement-tasks` |
| Allow Funding to reach Participation in `ARCHITECTURE.md` and `docs/bc-map.md`, and note ADR 0001's exceptions in the architecture tree | SAD §11 | before `/sdlc:implement-tasks` |
| Correct "no upper limit" in PRD §1 and the open amount length in SAD §11: the limit is 15 digits | [sync report](../contracts/api-sync-report.md), deferral 5 | before `/sdlc:implement-tasks` |
| Add the missing error branches to SAD §6 | sync report, deferral 2 | before `/sdlc:implement-tasks` |
| Choose the load-testing tool (T20) | SAD §11 | before `/sdlc:plan-tests` |
| Decide how functional tests are named: `scripts/functional.sh` expects `AC_<NNNN>_<n>`, the PRD has `AC-01` (T18, T19) | found while writing this plan | in `/sdlc:plan-tests` |

## Task map

Solid arrows are the dependencies in `tasks.json`. Dotted arrows are roadmap steps.

```mermaid
flowchart LR
    subgraph now [Can start now]
        T1["T1 migration"]
        T2["T2 transactions, logs"]
        T3["T3 pledge rules"]
        T4["T4 conditions, coverage"]
        T5["T5 repository"]
        T6["T6 make"]
        T7["T7 change, withdraw"]
        T8["T8 read"]
        T9["T9 daily check"]
    end
    subgraph later [Waits for roadmap steps 2 to 6]
        T10["T10 connect modules"]
        T11["T11 read routes"]
        T12["T12 write routes"]
        T13["T13 automatic withdrawal"]
        T14["T14 funding panel"]
        T15["T15 pledge form"]
        T16["T16 pledge list"]
        T17["T17 concurrency, logs"]
        T18["T18 browser: pledging"]
        T19["T19 browser: visibility"]
        T20["T20 load test"]
    end
    S2(["Step 2 sign-in"])
    S3(["Step 3 project page"])
    S4(["Step 4 investor verification"])
    S5(["Step 5 project stages"])
    S6(["Step 6 joining a project"])
    T1 --> T5
    T2 --> T5
    T3 --> T5
    T4 --> T6
    T5 --> T6
    T4 --> T7
    T5 --> T7
    T4 --> T8
    T5 --> T8
    T4 --> T9
    T5 --> T9
    T6 --> T10
    T7 --> T10
    T8 --> T10
    T9 --> T10
    T10 --> T11
    T11 --> T12
    T12 --> T13
    T12 --> T14
    T14 --> T15
    T14 --> T16
    T13 --> T17
    T15 --> T18
    T13 --> T19
    T16 --> T19
    T18 --> T19
    T12 --> T20
    S3 -.-> T10
    S4 -.-> T10
    S5 -.-> T10
    S6 -.-> T10
    S2 -.-> T11
    S4 -.-> T13
    S6 -.-> T13
    S3 -.-> T14
```

**In parallel:** T1 to T4 start together; T6 to T9 run together after T5; T13, T14 and T20 after T12; T15 and T16 after T14.

## Tasks

See [tracker.md](./tracker.md) for status and estimates. Machine contract: [tasks.json](./tasks.json). Its extra field `external` names the roadmap steps a task waits for.

| # | Task | Layer | Blocked by | DoD (short) |
|---|---|---|---|---|
| T1 | [Promote the staged funding migrations into one Alembic revision](./t01-promote-funding-migrations.md) | migration | — | revision applies and reverts on PostgreSQL 17.6 |
| T2 | [Add the serializable transaction helper and keep amounts out of logs](./t02-serializable-transactions-and-quiet-logs.md) | infra | — | conflict retried up to three tries; no parameter in any log |
| T3 | [Model the pledge with its amount, journal entries and rules](./t03-pledge-domain-model.md) | domain | — | unit tests for every pledge rule pass |
| T4 | [Define pledging conditions, funding coverage and what Funding asks other modules](./t04-pledging-conditions-and-coverage.md) | domain | — | every condition named; coverage rounding exact |
| T5 | [Store and query pledges with their change journal](./t05-pledge-repository.md) | infra | T1, T2, T3 | integration tests for writes and all queries pass |
| T6 | [Make a pledge](./t06-make-a-pledge.md) | app | T4, T5 | every branch of flow 1 has a passing test |
| T7 | [Change, take back and automatically withdraw pledges](./t07-change-and-withdraw-a-pledge.md) | app | T4, T5 | every branch of flows 4 and 5 has a passing test |
| T8 | [Read the funding figures and the idea owner's list](./t08-read-funding-figures-and-list.md) | app | T4, T5 | each role gets exactly its own data |
| T9 | [Write the daily check of totals and standing pledges](./t09-daily-check.md) | app | T4, T5 | finds planted mismatches; prints no amount |
| T10 | [Connect Funding to Accounts, Projects and Participation](./t10-connect-funding-to-other-modules.md) | wiring | T6, T7, T8, T9, step 3, step 4, step 5, step 6 | Funding runs on the real modules |
| T11 | [Add the routes that read figures and the list](./t11-read-routes.md) | ports | T10, step 2 | both GET routes answer as the contract says |
| T12 | [Add the routes that make, change and withdraw a pledge](./t12-write-routes.md) | ports | T11 | all three write routes answer as the contract says |
| T13 | [Withdraw pledges when a verification is removed or an investor leaves](./t13-withdraw-pledges-with-verification-or-role.md) | ports | T12, step 4, step 6 | pledge and status change commit together |
| T14 | [Show the funding figures on the project page](./t14-funding-panel.md) | ui | T12, step 3 | panel tests pass for visitor, member and failure |
| T15 | [Let an investor make, change and take back a pledge](./t15-pledge-form.md) | ui | T14 | form tests pass for every answer of the API |
| T16 | [Show the idea owner the list of pledges](./t16-pledge-list.md) | ui | T14 | list tests pass for standing, withdrawn and refused |
| T17 | [Prove that pledges cannot outlive a verification and amounts stay out of logs](./t17-concurrency-and-log-tests.md) | tests | T13 | no pledge survives the race; no amount in any log |
| T18 | [Test pledging in the browser](./t18-functional-tests-pledging.md) | tests | T15 | 13 criteria pass in Chromium |
| T19 | [Test visibility and automatic withdrawal in the browser](./t19-functional-tests-visibility.md) | tests | T13, T16, T18 | 9 criteria pass in Chromium |
| T20 | [Measure latency and throughput under load](./t20-load-test.md) | tests | T12 | p95 within targets at 10 requests per second |

T2, T9 and T20 have no criterion of their own; they serve the targets in PRD §6. AC-04 and AC-20 are withdrawn.

## Risks / Hard rules

- **No amount in any log or error answer** (PRD §6). T2 comes before anything stores an amount.
- **Every pledge change runs through T2's helper** at serializable isolation. A transaction that forgets loses the protection silently (ADR 0005).
- **Funding reaches other modules only through their public interfaces**, and no foreign key leaves the schema `funding`.
- **The API block holds no rule**, except the coordination in T13 (ADR 0001).
- **The web client computes no figure** and keeps amounts as strings.
- **Steps 4 and 6 are built before T13.** Until T13 is done, removing a verification or leaving a project withdraws nothing, so do not release pledging without it.
- PRD §6.1 requires a security review before release.
