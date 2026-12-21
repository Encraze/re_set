# Architecture

The portal is a modular monolith: one FastAPI application with an API block and six domain
modules, and one Vue web client that calls the API. Caddy serves the built client and proxies
`/api`; PostgreSQL holds the portal's data and Keycloak's; Keycloak signs members in.

## Modules

| Module | Owns | Reached by |
|---|---|---|
| Accounts | members, platform roles, investor verification | Projects, Participation, Funding, Discussion, Moderation, the API block |
| Projects | project pages, files, stages, live evidence | Participation, Funding, Discussion, Moderation, the API block |
| Participation | who joined a project, in which role | the API block |
| Funding | pledges and the pledged and concluded totals | the API block |
| Discussion | each project's forum | the API block |
| Moderation | flags, rulings, the reliability mark | the API block |

A module reaches another module only through its public interface. Accounts, Projects and
Participation form a chain in that order. Participation, Funding, Discussion and Moderation each
reach Accounts and Projects, and none of Funding, Discussion or Moderation reaches another of them.
Each module keeps its tables in a PostgreSQL schema named for it.

## Where it is decided

- The bounded contexts and their events: [docs/bc-map.md](docs/bc-map.md).
- The stack and the module structure, with their reasons: [docs/adr/0001-initial-setup.md](docs/adr/0001-initial-setup.md).
- The full building-block view and the decision records live in the AI context repo:
  [building block view](../re_set_kb/arch/05-building-block-view.md) and
  [architecture decisions](../re_set_kb/arch/09-architecture-decisions/README.md).
