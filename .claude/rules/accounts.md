---
paths:
  - "src/portal/accounts/**"
---

# Accounts module rules

- Tables live in the PostgreSQL schema `accounts`.
- PostgreSQL generates every id as a random UUID.
- Business rules raise typed errors and never an HTTP status; the API block maps them.
- Other modules reach Accounts only through its public interface, passing ids and plain data.
- Never log a password, token, cookie, session id or contact detail.
