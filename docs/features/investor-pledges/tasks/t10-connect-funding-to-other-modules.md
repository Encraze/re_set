---
id: T10
title: "Connect Funding to Accounts, Projects and Participation"
layer: "wiring"
deps: ["T6", "T7", "T8", "T9"]
external: ["roadmap step 3", "roadmap step 4", "roadmap step 5", "roadmap step 6"]
acs: ["AC-12", "AC-15", "AC-16", "AC-19", "AC-21"]
files_hint: ["src/portal/funding/__init__.py", "src/portal/funding/infrastructure/adapters.py", "src/portal/funding/daily_check.py", "src/portal/funding/README.md", "tests/integration/funding/test_adapters.py"]
owner: "Igor Roid"
estimate: "M"
status: "blocked"
---

# T10 — Connect Funding to Accounts, Projects and Participation

## Why

**This is where the epic meets the unbuilt roadmap steps.** [ADR 0004](../adr/0004-read-investor-role-through-participation.md), and the table of needs in [SAD §5](../sad.md).

**Waits for:** roadmap step 3 (project page), step 4 (investor verification), step 5 (project stages), step 6 (joining a project).

## What

- First compare the four steps' real interfaces with the table in SAD §5.
- Write one adapter per module that fulfils the protocols of T4 through that module's public interface.
- Publish Funding's six operations in `funding/__init__.py` and name them in the README.
- Add the command `python -m portal.funding.daily_check`, which exits with an error when it finds anything.

## Definition of Done

- [ ] each adapter is tested against the real module, including its use of the caller's transaction
- [ ] the pledge takes the project's currency (AC-19), and a new ask shows in the coverage (AC-12)
- [ ] the daily check command runs in the application's image
- [ ] Funding imports only the public interfaces of the three modules
- [ ] `make lint test` passes

## Notes

- **Do not replace a missing module with a stub.** If an interface is missing or differs from SAD §5, stop and report it.
- `ARCHITECTURE.md` and `docs/bc-map.md` must allow Funding to reach Participation by now, or a review rejects this task.
