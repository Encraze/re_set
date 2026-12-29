---
id: T1
title: "Promote the staged funding migrations into one Alembic revision"
layer: "migration"
deps: []
external: []
acs: ["AC-03"]
files_hint: ["docs/features/investor-pledges/migrations/20261229120000_create_pledges.up.sql", "docs/features/investor-pledges/migrations/20261229120000_create_pledges.down.sql", "docs/features/investor-pledges/migrations/20261229120001_create_pledge_changes.up.sql", "docs/features/investor-pledges/migrations/20261229120001_create_pledge_changes.down.sql"]
owner: "Igor Roid"
estimate: "S"
status: "todo"
---

# T1 — Promote the staged funding migrations into one Alembic revision

## Why

Every later task needs the tables. Derives from [data-model.md](../data-model.md) and [ADR 0002](../adr/0002-keep-pledge-rows-with-an-append-only-change-journal.md).

## What

- Write one revision under `migrations/versions/`, on top of whatever is the latest one at that moment, that runs both staged `.up.sql` files in order with `op.execute`.
- Its downgrade runs both `.down.sql` files in reverse order. Copy the SQL as it is.

## Definition of Done

- [ ] `sh scripts/migrate.sh upgrade head`, `downgrade -1` and `upgrade head` again all succeed
- [ ] after the downgrade the schema `funding` is gone
- [ ] a second standing pledge for the same investor and project is refused by the database (AC-03)
- [ ] `make lint test` passes

## Notes

- Needs Docker. The SQL has so far run only on PGlite, not on the project's PostgreSQL 17.6.
- Two staged pairs become one revision: the project keeps one linear Alembic history (`.claude/rules/migrations.md`), and SAD §7 expects one migration.
- Step 2 adds a revision too. If it lands first, this one follows it.
