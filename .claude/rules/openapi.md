---
paths:
  - "docs/features/*/contracts/**"
  - "src/portal/api/**"
  - "web/src/api/**"
---

# API contract rules

Based on the sdlc plugin's baseline. Where that baseline disagreed with `CLAUDE.md`, the AI context
repo or its approved sign-in contract
(`../re_set_kb/spec/0001-sign-in-to-the-portal-and-choose-a-display-name/contracts/openapi.yaml`),
those win; the lines concerned are marked "(project)".

## Where the contract lives

- `docs/features/<slug>/contracts/openapi.yaml` is the source of truth for a feature's HTTP surface.
  Routes, the client and the tests follow it.
- It is derived by `/sdlc:api-forge <slug>` from `data-model.md`, `sad.md` §6 and `PRD.md`. After an
  upstream change, run it again with `--reconcile`.
- `web/src/api/schema.d.ts` is generated from the running application, not from this file (project).
- `info.version` changes only with an explicit CHANGELOG line.

## Hard rules

- OpenAPI 3.1.0. Nullable is `type: [string, "null"]`, never `nullable: true`.
- Every error is an RFC 9457 `application/problem+json` body with `type`, `title`, `status` and
  `correlationId` (project; the baseline had `{code, message, details?}`).
- `type` is a stable kebab-case name such as `pledge-exists`, without a module prefix (project). One
  name has one typed error behind it. Extra data goes in named members beside the four.
- A validation problem lists `errors` with `field` and `message`, and never repeats the value (project).
- Shared types through `$ref` only. No `additionalProperties: true` on an answer.
- A request model lists the fields it accepts and refuses any other.
- No real personal data in examples.

## Defaults

- Paths start with `/api/`, without a version segment (project; the baseline had `/api/v1/`).
- The session cookie `__Host-portal-session` is the global security scheme (project; the baseline had
  `BearerAuth`). A public operation declares `security: []`, one that works both ways `[{}, sessionCookie]`.
- Every `POST`, `PUT`, `PATCH` and `DELETE` requires the header `X-State-Token` (project).
- JSON keys are camelCase (project; the baseline had snake_case). Values stored as codes in the
  database keep their snake_case spelling.
- Money crosses as a string of digits (project).
- Lists page by cursor (`after`, `before`, `limit`) in `{items, hasNext, hasPrev, nextCursor}`, never by
  offset. Ids are random, so the server looks up the sort position of the row the cursor names (project).
- An `Idempotency-Key` is needed only where neither a uniqueness rule nor a version check already makes
  a repeated request harmless (project).
- Status by class: 401 no session, 403 not allowed, 404 not found, 409 state or uniqueness conflict,
  422 validation (project; the baseline had 400), 429 rate limit, 5xx server.
