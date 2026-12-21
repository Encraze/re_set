# CLAUDE.md

The re-set portal: a web portal where people present projects, join them as followers,
contributors or investors, pledge funding and talk in each project's forum. This repository holds
the product's code. Its architecture, decisions, specs and plans live in the AI context repo
beside it, `../re_set_kb`: the arc42 tree under `arch/` is the source of every convention below,
and a change starts from a spec there.

## Stack

- **API and domain**: Python 3.13, FastAPI, SQLAlchemy 2.0 with psycopg, Alembic. Managed by uv
  from `pyproject.toml` and `uv.lock`.
- **Web client**: Vue 3 single-page application in TypeScript, built by Vite, with Vue Router and
  no component library. Managed by npm from `web/package.json` and `web/package-lock.json` on the
  Node LTS line `web/.nvmrc` names. API types are generated from the OpenAPI document.
- **Runtime**: containers under Docker Compose. Caddy is the reverse proxy and serves the built
  Web client; PostgreSQL holds the portal's database and Keycloak's; Keycloak is the identity
  provider. `compose.yaml` is what production runs; `compose.override.yaml` adds the developer
  machine's stand-ins: Mailpit for the mail relay, and the database published on port 5432.
  Uploaded files go to an Amazon S3 bucket at an endpoint set per environment; the object store
  has no local stand-in, so code that stores files reaches S3 from every environment.
- **Tests**: pytest with coverage for the API, Vitest with happy-dom for the Web client,
  pytest-playwright driving Chromium for the functional tests.

## Commands

Run from the repository root. The shell scripts run under bash or sh.

| What | Command |
|---|---|
| Install | `uv sync && npm --prefix web ci` |
| Lint and types | `uv run ruff check . && uv run ruff format --check . && uv run mypy src && npm --prefix web run lint && npm --prefix web run type-check` |
| Unit tests with coverage | `uv run pytest tests/unit --cov=portal --cov-report=term --cov-report=xml:coverage.xml && npm --prefix web run test:coverage` |
| Smoke test | `sh scripts/smoke.sh`: builds the images, starts the stack, probes `http://localhost/api/health` and `http://localhost/` through the proxy, tears it down |
| Migrations | `sh scripts/migrate.sh upgrade head` applies, `sh scripts/migrate.sh downgrade -1` reverts; both start the database first, and `uv run alembic upgrade head` works against a database already running |
| New migration | `uv run alembic revision -m "<what changes>"`, against a running database |
| Functional tests | `sh scripts/functional.sh [AC_<NNNN>_<n> ...]`: starts the whole stack, runs the tests in Chromium, writes `test-results/functional.xml`, tears the stack down |
| Run the stack | `sh scripts/local-secrets.sh && docker compose up --build --wait`, then open `http://localhost/`; Mailpit's inbox is at `http://localhost:8025/` |
| Web client in dev mode | `npm --prefix web run dev`, which proxies `/api` to the stack on port 80 |
| Regenerate API types | `uv run python -c "import json; from portal.main import app; print(json.dumps(app.openapi()))" > openapi.json && npm --prefix web run gen:api` |

The Makefile wraps these: `make dev`, `make test`, `make lint`, `make smoke`, `make migrate`,
and `make functional AC="AC_0001_1"`. CI (`.github/workflows/ci.yml`) runs lint, unit tests,
smoke, migrations and functional tests on every push and pull request; a red check blocks the
merge, so run `make lint test` before pushing.

Unit line coverage below 80% fails the unit command on either side. The smoke and functional
scripts run under `COMPOSE_PROJECT_NAME` when it is set, and under their own project names
otherwise, so they never touch a stack started with plain `docker compose up`.

## Layout

```
src/portal/
  main.py            the FastAPI application, `portal.main:app`
  config.py          settings from the environment; secrets read from files
  db.py              the one SQLAlchemy engine
  api/               the API block: routes, request and answer models, the error handler
  accounts/          members, platform roles, investor verification
  projects/          project pages, files, stages, live evidence
  participation/     who joined a project and in which role
  funding/           pledges and the pledged and concluded totals
  discussion/        each project's forum
  moderation/        flags, rulings, the reliability mark
migrations/          Alembic, one linear history
tests/unit/          pytest unit tests
tests/functional/    Playwright tests against the running stack
web/src/             the Vue client: views/, router.ts, api/ (client.ts and the generated schema.d.ts)
deploy/              the reverse proxy's image and Caddyfile, Keycloak's realm, PostgreSQL's init script
scripts/             local-secrets.sh, smoke.sh, migrate.sh, functional.sh
```

## Architecture

@ARCHITECTURE.md

Dependency rule, enforced by review: a module reaches another module only through its public
interface, and only a module earlier in the order Accounts, Projects, Participation. Funding,
Discussion and Moderation do not reach each other. The API block reaches the modules, never the
reverse. Each module's README names its public interface.

No module has a public interface yet. Each module's README says the first spec that changes it
defines one, so take a module's interface from its spec, not from the code.

## Conventions

- **Modules own their data.** Each domain module keeps its tables in a PostgreSQL schema named
  for it.
- **The API block decides nothing.** Routes bind each request to a model that lists the fields
  it accepts, call a module's interface and answer JSON. Business rules live in the modules, which
  raise typed business errors and never an HTTP status; one handler maps every error to an
  RFC 9457 problem response with the correlation id.
- **The Web client holds no business rule and no token.** It calls the API on its own origin with
  `fetch`, typed by `web/src/api/schema.d.ts`, which is regenerated whenever the API changes.
- **Persistence.** PostgreSQL generates every id as a random UUID; a table two writers may update
  carries a version column checked on update; one use case is one transaction, with no remote call
  inside it. Schema changes are Alembic migrations that work with the version still running.
- **Secrets are files, never environment values.** Compose mounts each secret into the containers
  that read it; locally `scripts/local-secrets.sh` writes them under `.secrets/`, which git
  ignores. A missing secret fails the boot.
- **Logging.** JSON lines to standard output, each with the correlation id; never a password,
  token, cookie, session id, secret, contact detail or pledge amount.
- **Functional tests** name the criterion they verify in the function name, lower-cased, as
  `test_ac_0001_1_<what>`, so `scripts/functional.sh AC_0001_1` selects them.
- **Style.** Ruff and mypy in strict mode for Python, line length 100, Google-style docstrings in
  the imperative; ESLint with typescript-eslint's type-checked rules and Prettier for the client,
  with TypeScript in strict mode.
- **Images and actions are pinned** to a version; dependencies install from the lock files.
