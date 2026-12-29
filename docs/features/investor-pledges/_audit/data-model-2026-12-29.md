# Data model audit — investor-pledges, 2026-12-29

## Generated files

- [`data-model.md`](../data-model.md)
- `migrations/20261229120000_create_pledges.up.sql` and `.down.sql`
- `migrations/20261229120001_create_pledge_changes.up.sql` and `.down.sql`
- `.claude/rules/migrations.md`, which did not exist; adapted from the plugin's baseline

The migrations are **staged**, not in the live `migrations/` tree. `/sdlc:implement-tasks` promotes them. The live tool is Alembic with one linear history (last revision `0001`), so promoting means one new revision that runs both `.up.sql` files in order, and both `.down.sql` files in reverse order to downgrade. SAD §7 also expects one migration.

## Where the project's rules replaced the plugin's defaults

| Topic | Plugin default | Used here | Source |
|---|---|---|---|
| Ids | UUID v7 from the application | random UUID from PostgreSQL | `CLAUDE.md`, SAD §8 |
| Concurrent updates | not covered | `version` column | `CLAUDE.md`, AC-07 |
| Table location | not covered | schema `funding`, no foreign key into other modules | `CLAUDE.md`, persistence concept |
| Live migrations | timestamped SQL files | staged as SQL, promoted into Alembic | `CLAUDE.md` |
| Change date | `created_at` only | also `last_changed_at` on pledges | AC-06, AC-10, AC-13 |

## Drift

- **Schema against code:** skipped, because the Funding module is empty.
- **Model against PRD and SAD:** the pledge and the change journal both have a table, and no table lacks an origin. Everything else the PRD names belongs to other modules.
- `sad.md` has no §6.4 with an ER stub. The relationship comes from ADR 0002 and the flows in §6.
- `pledge_changes.pledge_version` is not in ADR 0002's list of journal fields. The reason is in the data model's design notes.
- SAD §11 still lists the limit on an amount's length as open. The author chose 15 digits on 2026-12-29.

## Checks

| Check | Result |
|---|---|
| Table and file naming | pass |
| `.down.sql` reverses `.up.sql` | pass: applied, applied again, reverted and reapplied |
| Foreign keys indexed | pass: `pledge_id` leads `uq_pledge_changes_pledge_version` |
| Forbidden features | pass: none found |
| Constraints | pass: a second standing pledge, a 16-digit amount, a duplicate journal version and deleting a pledge with entries are all refused |
| Index use | pass: the total, the withdrawal of all pledges and the rate limit each use their index, with 20,000 other rows |
| `erDiagram` | pass: parsed with Mermaid |

The SQL ran on PGlite, which is PostgreSQL 19.0 in WebAssembly, because Docker was not running. It has **not** run on the project's PostgreSQL 17.6. CI will do that once the revision is promoted.

## Breaking changes

None. Both tables are new.

## TBDs

- `data-model.md`, "Open points": how long pledges and the journal are kept, and what happens when an account is deleted. Due before launch, owner Igor Roid.
