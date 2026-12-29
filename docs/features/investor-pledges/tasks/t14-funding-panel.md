---
id: T14
title: "Show the funding figures on the project page"
layer: "ui"
deps: ["T12"]
external: ["roadmap step 3"]
acs: ["AC-10", "AC-11", "AC-12", "AC-15", "AC-16", "AC-18", "AC-21", "AC-22"]
files_hint: ["web/src/api", "web/src/components/FundingPanel.vue", "web/src/components/FundingPanel.spec.ts", "web/src/views"]
owner: "Igor Roid"
estimate: "L"
status: "blocked"
---

# T14 — Show the funding figures on the project page

## Why

US-04, US-06 and US-08: [SAD §4 and §6, flow 3](../sad.md).

**Waits for:** roadmap step 3 (project page).

## What

- Regenerate `web/src/api/schema.d.ts` and add typed calls for all five operations in `web/src/api/funding.ts`.
- The panel: total, ask, coverage, last-changed date and the non-binding note. For a visitor, one line that members can see the figures after signing in.
- All missing conditions, each with what to do about it.
- Place the panel on step 3's project page, loading after the page itself.

## Definition of Done

- [ ] the note always stands beside the total, also at 0 (AC-10, AC-11)
- [ ] coverage is shown exactly as received, `<0.1` and above 100 included
- [ ] every missing condition is named (AC-22), and pending approval reads differently from none (AC-15)
- [ ] if the figures fail to load, the rest of the page still shows
- [ ] large totals appear without loss of digits
- [ ] `make lint test` passes

## Notes

- No component library and no state library. Reuse the project page's components, styles and message display from steps 2 and 3; add only the panel.
- The client computes nothing: every figure comes from the API.
