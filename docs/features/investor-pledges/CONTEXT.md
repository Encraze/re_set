---
status: Living
updated_at: "2026-12-28"
---

# Domain Context — investor-pledges

<!--
CONTEXT.md is the domain glossary — not a PRD and not a scratch pad. NO implementation
detail here (no datastore/broker/framework names, no API contracts) — only domain words
and the boundaries between them. Implementation choices live in the SAD and ADRs;
behaviour lives in PRD.md.

Multi-context repos: each bounded context has its own CONTEXT.md at its root path
(registered in CONTEXT-MAP.md). System-wide terms that span all contexts live in the
repo-root CONTEXT.md. Never duplicate a term across files — pick one owner.

Terms get fixed inline, the moment they surface in an interview / PRD / review — never
batched «I'll consolidate later». Empty H2 → prune before commit; keep only the sections
that carry real content. ## Glossary is mandatory; the other two are optional.
-->

## Glossary

<!-- One line per term: name · one-sentence canonical definition · one-sentence boundary
     (what it is NOT / the concept it gets confused with). Alphabetical once there are a few. -->
- concluded pledge — A pledge the project's owner has marked as matched by a formal deal made off the portal. NOT pledge that is not yet concluded (a stated intention with no formal deal behind it); NOT payment (a transfer of money, which happens off the portal).
- concluded total — The sum of a project's concluded pledges. NOT pledged total (which also counts pledges not yet concluded).
- funding ask — The amount the project's owner says the project needs. NOT pledged total (the sum investors have stated they are ready to invest).
- pledge — An amount a verified investor states they are ready to invest in a project; it moves no money. NOT payment (a transfer of money, which happens off the portal).
- pledged total — The sum of a project's standing pledges, concluded or not. NOT concluded total (the sum of only the concluded pledges); NOT funding ask (the amount the owner says the project needs).
- verified investor — A member whose investor verification an administrator approved, which lets them pledge. NOT investor (the role a member takes on one project); NOT a member with confirmed identity (verification checks contact details and a professional profile, not who the person is).
