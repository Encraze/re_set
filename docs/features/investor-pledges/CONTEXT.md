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
- administrator — A platform role that approves investor verification. NOT idea owner (who manages one project and has no platform role).
- concluded pledge — A pledge the project's owner has marked as matched by a formal deal made off the portal. NOT pledge that is not yet concluded (a stated intention with no formal deal behind it); NOT payment (a transfer of money, which happens off the portal).
- concluded total — The sum of a project's concluded pledges. NOT pledged total (which also counts pledges not yet concluded).
- funding ask — The amount the project's owner says the project needs. NOT pledged total (the sum investors have stated they are ready to invest).
- funding coverage — The pledged total as a percentage of the funding ask; it can exceed 100%. NOT money raised (no money moves through the portal).
- idea owner — The member who created a project page and manages it; other entries here call them the project's owner. NOT verified investor (a status that lets a member pledge).
- investor — A member who joined a project to pledge. NOT verified investor (a platform-wide status).
- member — Anyone signed up and signed in; takes a role on each project separately. NOT visitor (someone browsing without signing in).
- pledge — An amount a verified investor states they are ready to invest in a project; it moves no money. NOT payment (a transfer of money, which happens off the portal).
- pledged total — The sum of a project's standing pledges, concluded or not. NOT concluded total (the sum of only the concluded pledges); NOT funding ask (the amount the owner says the project needs).
- standing pledge — A pledge that currently counts toward the pledged total because it is neither withdrawn nor rejected. NOT withdrawn pledge (one that no longer counts).
- verified investor — A member whose investor verification an administrator approved, which lets them pledge. NOT investor (the role a member takes on one project); NOT a member with confirmed identity (verification checks contact details and a professional profile, not who the person is).
- visitor — Someone browsing without signing in. NOT member (anyone signed up and signed in).
- withdrawn pledge — A pledge that no longer counts toward the pledged total, because its investor took it back, lost their verification or left the project. NOT rejected pledge (one the idea owner turned down).
