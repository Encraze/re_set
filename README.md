# re-set

A web portal where people present projects, join them as followers, contributors or investors,
pledge funding and talk in each project's forum. Money and contracts stay offline; the portal
presents and tracks.

## Run it

```
make dev       # the stack on http://localhost/, Mailpit on http://localhost:8025/
make test      # unit tests with coverage, API and web client
make lint      # ruff, mypy, ESLint and the type checker
```

Every target is listed in the [Makefile](Makefile). The commands behind them are in
[CLAUDE.md](CLAUDE.md#commands).

## Read next

- [SPEC.md](SPEC.md): goals, non-goals and where the acceptance criteria live.
- [ARCHITECTURE.md](ARCHITECTURE.md): the modules and how they depend on each other.
- [docs/bc-map.md](docs/bc-map.md): the bounded contexts and their events.
