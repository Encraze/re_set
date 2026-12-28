---
status: Confirmed
owner: "Igor Roid"
reviewers: []
updated_at: "2026-12-28"
feature_size: TBD     # set by sdlc:classify-size
stage: "01"
depth: medium
ticket: "none (roadmap step 7)"
value_score:
  rice: 35
  state: confirmed
  confirmed_at: "2026-12-28"
feasibility_state: confirmed
---

# Idea Brief — Investor pledges

## 1. Raw idea
> Verified investors pledge, and the pledged total shows live

Chosen by the author from the roadmap's wording of step 7.

## 2. Problem
Members see a project but cannot tell whether anyone is ready to back it with money. This is an assumption: the portal has not launched and nothing has been tried with real members.

## 3. Users
- **Signed-in members** (main): judge a project by whether it has backing. They see totals only.
- **Verified investors**: state, edit or withdraw an amount. They are the only people who can pledge.
- **Project owners**: see each pledge on their own project.
- Signed-out visitors see no money figures.

Frequency is unknown. The pilot assumes 100 members in a quarter (§11).

## 4. Why now
Investment is the point of the portal; without it, the portal is a catalogue of ideas. There is no external deadline. The feature also comes before roadmap step 10, where owners conclude or reject pledges.

## 5. Out of scope
- Moving money or handling contracts on the portal
- Concluding or rejecting a pledge, and showing the concluded total (step 10)
- Reversing a concluded pledge (step 11)
- Investor verification (step 4) and joining a project (step 6), which must exist first
- Backer count, pledge history and reminders (parked in §14)

## 6. Competitive analysis
Value scores are our own judgement of how well each feature answers the problem in §2.

| # | Product · URL | Features | Value (1-5) | Gap |
|---|---|---|---|---|
| 1 | Kickstarter · [help](https://help.kickstarter.com/hc/en-us/articles/115005133013-Can-I-cancel-a-pledge) | Pledge can be changed or cancelled while live; raised amount, goal and backers shown | Change/cancel 4; progress 5 | The card is charged when a project succeeds, so it does not serve deals made elsewhere |
| 2 | Wefunder · [reservations](https://wefunder.helpjuice.com/reservations/what-does-it-mean-to-%22reserve%22-an-investment) | Non-binding reservation, confirmed later | Reserve 4; confirm 4 | Leads to investing on the platform, not to an offline deal |
| 3 | Republic · [reservations](https://republic.com/help/what-is-an-investment-reservation-1) | Non-binding reservation, can be changed; private by default | Reserve 4; privacy 4 | Tied to a later securities offering on the platform |
| 4 | Crowdcube · [Monzo case](https://monzo.com/blog/2017/03/14/12000000/) | Pre-registration with a stated amount | Pre-register 4; total 3 | Collects interest ahead of one campaign, not across a project's life |
| 5 | Gust · [investor groups](https://gust.com/investors) | Investor groups track commitments | Tracking 3; public signal 1 | Serves investor groups, not a public community |

Searched 2026-12-28. Read from search summaries, not checked on live campaign pages:
1. "Kickstarter help pledge change or cancel pledge…" and "Kickstarter project page shows amount pledged…". The progress display comes from third-party pages that mirror campaigns.
2. "Wefunder testing the waters reservations non-binding…"
3. "Republic crowdfunding reservation OR indication of interest…"
4. "Crowdcube pre-registration expressions of interest…"
5. "AngelList OR Gust soft commitments…"

## 7. Strategic approaches
Every target below is a proposal; nothing has been measured. The shared metric is the median share of the funding ask covered by the pledged total, per project, after 90 days.

### Approach A — One pledge, one total
- **Thesis**: an investor states, edits or withdraws one amount, and members see the total beside the ask when they open the page.
- **For whom**: signed-in members
- **Outcome metric**: 0% → 10%
- **Key trade-off**: the total does not change while someone is watching
- **Effort signal**: M, low end
- **Recommended?** ◯

### Approach B — Backing that stays current
- **Thesis**: members also see how many verified investors stand behind the total and how recently they reaffirmed.
- **For whom**: signed-in members; owners also see which pledges have gone quiet
- **Outcome metric**: 0% → 30%
- **Key trade-off**: investors get repeated requests, and the signals stay hidden while backers are few
- **Effort signal**: L
- **Recommended?** ◯

### Approach C — Live progress toward the ask
- **Thesis**: members see the total move live against the ask, with the share covered and the date it last changed.
- **For whom**: signed-in members; owners know whom to follow up with
- **Outcome metric**: 0% → 25%
- **Key trade-off**: shows how much is backed and how recently, not by how many people
- **Effort signal**: M
- **Recommended?** ●

## 8. Multi-perspective feedback

### Engineer
- A is the simplest and easiest to keep consistent.
- B adds several moving parts at once and costs the most to run.
- C adds live updates at moderate cost; refreshing at intervals would remove most of it.
- All three can reveal an individual pledge through the total. C makes it easiest.

### Executive
- C delivers the promised live total within the planned size.
- A is cheap but drops "live", which the roadmap promises.
- B best answers the risk of pledges nobody follows through on, but delays step 10 for unproven signals.

### UX-researcher
- The share of the ask is understood at a glance.
- "Non-binding" must be visible beside the total, or members may read it as money raised.
- Investors wait for approval before a first pledge, so that state needs a clear message.
- Live changes must also be announced to people using screen readers.

### Synthesis matrix
| | Engineer | Executive | UX |
|---|:---:|:---:|:---:|
| App. A | + simple, consistent, minimal integration | 0 cheap, misses promised "live" | 0 clear, weak backing signal |
| App. B | − many parts, highest running load | − costly, signals hidden at launch | 0 richest answer, heaviest load |
| App. C | 0 moderate cost, amounts can leak | + meets roadmap promise, planned size | + glanceable progress, low friction |

## 9. Trade-offs and edge cases

### Trade-offs per approach
| Approach | Pros | Cons |
|---|---|---|
| A | Fastest to build; least to maintain | Not live; no sense of freshness |
| B | Most believable signal | Largest; weakest while the portal is empty |
| C | Shows the success measure on screen | Backer breadth unknown; live changes expose amounts |

### Edge cases
- A project has one pledge, so the total equals that investor's amount.
- A member compares the total before and after a change.
- Pledges exceed the ask, so the share passes 100%.
- The owner changes the ask, or has not set one.
- An investor loses verified status or leaves the project.
- A large pledge is withdrawn just before a deal.
- An investor goes inactive, but the pledge still counts.
- Two changes to the same pledge happen at once.

## 10. Risks
- **Top risk: totals inflated by pledges nobody means.** Pledging is free, and verification does not confirm identity. One exposed fake would discredit every total. Signal: a few new accounts supply most of a project's total.
- **Individual amounts can be worked out from the total**, which conflicts with the rule that only the owner sees them. Unresolved (§15).
- **Every project shows zero at launch.** No investors are recruited yet, and a public zero can read as rejection.
- **A public total may look like an investment offer.** The project's earlier brief holds that nothing on the portal is legally binding; no lawyer has confirmed what that means for a public total.

## 11. RICE — Claude proposed
- **Reach (R)**: 100 members per quarter. A pilot assumption, not measured (§3).
- **Impact (I)**: 2. Investment is the point of the portal, but a pledge is not money (§2, §8 Executive).
- **Confidence (C)**: 0.7. Claude proposed 0.5 because the problem is untested and §15 is open; the author raised it.
- **Effort (E)**: 4 person-weeks, the middle of size M (§7), without steps 4 and 6.
- **RICE = 100 × 2 × 0.7 / 4 = 35**
- **State**: confirmed

## 12. Feasibility — Claude proposed
- [☑] **Tech**: the portal's skeleton runs and has an empty Funding module. No similar feature has shipped to compare with.
- [☑] **Skills**: confirmed by the author. The repository shows only the skeleton as evidence.
- [☑] **Time**: the author's decision, as there is no deadline. Claude proposed ☐, because sign-in, project pages, investor verification and joining are not built yet.
- **State**: confirmed

## 13. Recommendation
**Selected: Approach C** — It scores RICE 35 (§11), and all three feasibility checks are confirmed, with work starting only after the earlier roadmap steps (§12). The Executive cell in §8 rates it + because it meets the roadmap's promise within the planned size. It also puts the success measure, the share of the ask covered, on the screen. In §6, Kickstarter shows this kind of progress but charges the card when a project succeeds; C offers it for deals made off the portal.

**Locked-in pointer**: the PRD covers pledging, editing, withdrawing, the owner's list, and a live total with the share of the ask and the last-changed date. It must first settle how the total avoids revealing individual pledges.

## 14. Parked & rejected approaches
| # | Approach | Status | Reason | Revisit trigger |
|---|---|:---:|---|---|
| A | One pledge, one total | parked | Drops the promised live total | Live updates prove too costly |
| B | Backing that stays current | parked | Size L; signals hidden while backers are few | Many pledges go stale, or members doubt the totals |

## 15. Open questions
- [ ] How does the total avoid revealing an individual pledge, especially with one backer? — owner: Igor Roid, due: before the PRD
- [ ] Do members actually want this? Talk to several before building. — owner: Igor Roid, due: before the PRD
- [ ] What happens to a pledge when an investor loses verified status or leaves the project? — owner: Igor Roid, due: in the PRD
- [ ] What does a project with no pledges show? — owner: Igor Roid, due: in the PRD
- [ ] Is a public total acceptable legally in the countries served? — owner: Igor Roid, due: before launch
- [ ] Is 25% after 90 days the right target? — owner: Igor Roid, due: in the PRD

## Related
- [Glossary](./CONTEXT.md)
- [Portal idea brief](../../../../re_set_kb/intents/0001-build-a-portal/idea-brief.md)
- [Roadmap, step 7](../../../../re_set_kb/roadmap/roadmap.md)

## DoD self-check
- [x] 15 sections present
- [x] No anti-pattern terms (Postgres/Redis/etc.)
- [x] Length ≤ 5 pages (~2200 words)
- [x] Frontmatter status: Confirmed
- [x] RICE confirmed (state: confirmed)
- [x] Feasibility confirmed (state: confirmed)
- [x] Recommendation present with rationale citing 4 upstream sections (§6, §8, §11, §12)
