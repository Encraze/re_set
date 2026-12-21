# 0001. Initial setup of the product repository

Status: accepted, with the foundation and skeleton commits.

## Context

The decisions that shape the product are recorded in the AI context repo: the
[application stack](../../../re_set_kb/arch/09-architecture-decisions/0001-application-stack.md),
the [module structure](../../../re_set_kb/arch/09-architecture-decisions/0002-module-structure.md),
[data persistence](../../../re_set_kb/arch/09-architecture-decisions/0003-data-persistence.md),
[identity provider](../../../re_set_kb/arch/09-architecture-decisions/0004-identity-provider.md) and
[production hosting](../../../re_set_kb/arch/09-architecture-decisions/0005-production-hosting.md).

## Decision

This repository implements those five decisions and does not restate them. The skeleton
creates one package per module under `src/portal/`, the Vue client under `web/`, the Compose
stack under the repository root, and the scripts that run its checks.

## Consequences

- A change to a decision starts in the AI context repo, as a new record, not in this file.
- The layout in [CLAUDE.md](../../CLAUDE.md#layout) and the structure in
  [ARCHITECTURE.md](../../ARCHITECTURE.md) follow from those decisions. Keep them in step with
  each other when the structure changes.
