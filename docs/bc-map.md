# Bounded context map

Six contexts, one per module in `src/portal/`. The map follows the building-block view in the
[AI context repo](../../re_set_kb/arch/05-building-block-view.md), and the terms are in its
[glossary](../../re_set_kb/arch/12-glossary.md).

```mermaid
flowchart LR
  Projects -->|"reads member"| Accounts
  Participation -->|"add / remove participant"| Projects
  Participation -->|"reads member"| Accounts
  Funding -->|"add investor"| Projects
  Funding -->|"reads investor"| Accounts
  Discussion -->|"adds comment"| Projects
  Discussion -->|"reads member"| Accounts
  Moderation -->|"reads and updates project"| Projects
  Moderation -->|"reads and updates account"| Accounts
```

An arrow points from a module to the module it reaches through a public interface, and its label
says what the first module does across it. Accounts reaches no other module. Funding,
Discussion and Moderation do not reach each other, and Participation reaches no module but
Projects and Accounts.

## Level and reasons

The structure is a modular monolith: one process and one database, with each context as a module
that owns its tables and talks to others through a public interface. The reasons are in
[ADR 0002](../../re_set_kb/arch/09-architecture-decisions/0002-module-structure.md): the pilot has
a small team and a small load, the Originator asked for minimal infrastructure, and modules can
move into services later without rewriting their callers. Its cost is that the boundaries hold by
review rather than by the tools, so each arrow above is the rule a review checks.

## Events

Written in an event storming lite session: the events came from the idea brief and the first
PRD, and each one belongs to the context that records it.

| # | Event (past tense) | Context |
|---|---|---|
| 1 | MemberSignedUp | Accounts |
| 2 | EmailConfirmed | Accounts |
| 3 | DisplayNameSet | Accounts |
| 4 | ProjectPublished | Projects |
| 5 | ProjectStageChanged | Projects |
| 6 | LiveEvidenceAdded | Projects |
| 7 | MemberJoinedProject | Participation |
| 8 | PledgeMade | Funding |
| 9 | PledgeConcluded | Funding |
| 10 | ThreadPosted | Discussion |
| 11 | ProjectFlagged | Moderation |
| 12 | ReliabilityMarkSet | Moderation |

## Glossary

The terms each module uses are listed in its README. The shared meanings are in the
[glossary](../../re_set_kb/arch/12-glossary.md).
