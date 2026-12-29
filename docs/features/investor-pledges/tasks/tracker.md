# Tracker — investor-pledges

> Status of every task in the epic. `implement-tasks` updates `done` as it commits each task.
> States: `todo` · `in_progress` · `blocked` · `review` · `done`.
> `blocked` here means that the task itself waits for a roadmap step. Tasks behind it wait too.

| # | Task | Layer | Owner | Estimate | Blocked by | Waits for roadmap | Status |
|---|---|---|---|---|---|---|---|
| T1 | [Promote the staged funding migrations into one Alembic revision](./t01-promote-funding-migrations.md) | migration | Igor Roid | S | — | — | todo |
| T2 | [Add the serializable transaction helper and keep amounts out of logs](./t02-serializable-transactions-and-quiet-logs.md) | infra | Igor Roid | L | — | — | todo |
| T3 | [Model the pledge with its amount, journal entries and rules](./t03-pledge-domain-model.md) | domain | Igor Roid | M | — | — | review |
| T4 | [Define pledging conditions, funding coverage and what Funding asks other modules](./t04-pledging-conditions-and-coverage.md) | domain | Igor Roid | M | — | — | review |
| T5 | [Store and query pledges with their change journal](./t05-pledge-repository.md) | infra | Igor Roid | L | T1, T2, T3 | — | todo |
| T6 | [Make a pledge](./t06-make-a-pledge.md) | app | Igor Roid | M | T4, T5 | — | todo |
| T7 | [Change, take back and automatically withdraw pledges](./t07-change-and-withdraw-a-pledge.md) | app | Igor Roid | L | T4, T5 | — | todo |
| T8 | [Read the funding figures and the idea owner's list](./t08-read-funding-figures-and-list.md) | app | Igor Roid | M | T4, T5 | — | todo |
| T9 | [Write the daily check of totals and standing pledges](./t09-daily-check.md) | app | Igor Roid | M | T4, T5 | — | todo |
| T10 | [Connect Funding to Accounts, Projects and Participation](./t10-connect-funding-to-other-modules.md) | wiring | Igor Roid | M | T6, T7, T8, T9 | step 3 (project page), step 4 (investor verification), step 5 (project stages), step 6 (joining a project) | blocked |
| T11 | [Add the routes that read figures and the list](./t11-read-routes.md) | ports | Igor Roid | M | T10 | step 2 (sign-in) | blocked |
| T12 | [Add the routes that make, change and withdraw a pledge](./t12-write-routes.md) | ports | Igor Roid | M | T11 | — | todo |
| T13 | [Withdraw pledges when a verification is removed or an investor leaves](./t13-withdraw-pledges-with-verification-or-role.md) | ports | Igor Roid | M | T12 | step 4 (investor verification), step 6 (joining a project) | blocked |
| T14 | [Show the funding figures on the project page](./t14-funding-panel.md) | ui | Igor Roid | L | T12 | step 3 (project page) | blocked |
| T15 | [Let an investor make, change and take back a pledge](./t15-pledge-form.md) | ui | Igor Roid | L | T14 | — | todo |
| T16 | [Show the idea owner the list of pledges](./t16-pledge-list.md) | ui | Igor Roid | M | T14 | — | todo |
| T17 | [Prove that pledges cannot outlive a verification and amounts stay out of logs](./t17-concurrency-and-log-tests.md) | tests | Igor Roid | M | T13 | — | todo |
| T18 | [Test pledging in the browser](./t18-functional-tests-pledging.md) | tests | Igor Roid | L | T15 | — | todo |
| T19 | [Test visibility and automatic withdrawal in the browser](./t19-functional-tests-visibility.md) | tests | Igor Roid | L | T13, T16, T18 | — | todo |
| T20 | [Measure latency and throughput under load](./t20-load-test.md) | tests | Igor Roid | M | T12 | — | todo |

**Total:** 20 tasks, ~13.25 person-days (S = 2 h, M = half a day, L = one day). T1 to T9, which can start now, are ~5.75 of them.
