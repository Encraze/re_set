# Specification

What the portal is for and what it is not. The full problem, users and constraints are in the
[idea brief](../re_set_kb/intents/0001-build-a-portal/idea-brief.md). Each change is specified
in the AI context repo before it is built: the [first PRD](../re_set_kb/prd/0001-members-sign-up-sign-in-and-set-the-name-other-members-see.md)
and its [specs](../re_set_kb/spec/spec-tracker.md) list the acceptance criteria.

## Goals

- An idea owner publishes a project page and moves it through its stages: idea, funding, prep,
  implementation, live.
- Members join a project as followers, contributors or investors.
- Each project shows its pledged total and its concluded total side by side.
- Each project has a forum where its history stays readable.
- A project that is live shows evidence, and members can flag evidence that does not convince them.

## Non-goals

- No payments and no contracts are processed on the portal. Money and agreements happen offline.
- No real-time chat. Talk happens in forum threads.
- No stored identity documents for investor verification.

## Acceptance criteria

The criteria are numbered in each PRD and each spec. A criterion is verified by a functional test
named after its id, as `test_ac_<nnnn>_<n>_<what>`, and run with `make functional`.
