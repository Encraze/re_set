---
paths:
  - "src/portal/funding/**"
---

# Funding module rules

- Tables live in the PostgreSQL schema `funding`.
- PostgreSQL generates every id as a random UUID.
- Funding does not reach Discussion or Moderation; it may reach Accounts, Projects and
  Participation only through their public interfaces.
- Business rules raise typed errors and never an HTTP status; the API block maps them.
- Never log a pledge amount.
- A table two writers may update carries a version column checked on update.
