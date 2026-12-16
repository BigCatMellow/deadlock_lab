# Discovery roadmap

## Parent outcome

Determine, by reproducible comparisons, whether a new companion architecture or new interaction capability improves player outcomes enough to justify adoption. Deliver a ranked, evidence-backed set of retain/trial/reject decisions, runnable prototypes for promising options, and a recommendation for the next product direction. A decision to retain the old app is a successful possible outcome. Do not equate a new repo with a mandatory rewrite.

**Authority:** the owner requested a clean starting point and approved building the discovery project on 2026-12-15. See [AGENTS](AGENTS.md) for the bounded envelope; no release or replacement approval. The initial scope is a lab, not a new production app.

## Reality and proof

The [baseline and discovery brief](research/initial-discovery.md) owns the inspected evidence and unknowns. Existing companion has hosted and single-file offline builds, JSON data, local-only behavior, custom Python build, Playwright checks and current MOBA research. Preserve these as comparison requirements, not as immutable lab implementation choices. Compare direct-file and served-offline distribution separately. Preserve user experience and saved-data compatibility if proposing adoption.

DONE for the initial discovery arc requires:
- evidence for actual incumbent behavior and constraints (pinned revision; reproduce one representative workflow);
- source-grounded comparison of at least native browser, compiled component and one structurally distinct approach; include do-nothing and failure paths;
- same frozen tasks and data for at least two viable prototypes, with correct answers, interaction counts, actual user/observed timings where available, offline behavior, build/reproduction effort, keyboard/touch accessibility and regression evidence;
- one beyond-website candidate tested or rejected on documented evidence; no fabricated improvement claim;
- explicit recommendation, cost, downside, uncertainty, smallest next step; independent challenge of substantive findings before adoption recommendation.

## Phases

1. **Bootstrap and establish controls.** Create contract, roadmap, evidence, first task, and initial runnable control/treatment experiment. Verify files and logic, then obtain independent review; no runtime machinery needed.
2. **Baseline and comparable experiments.** Run the existing app read-only at a pinned commit. Freeze a representative search/navigation task set and capture actual results. Compare the lab's browse and search treatments, then build the strongest alternative implementation (native components vs compiled components with a build tool). Evaluate build and offline packaging independently. Reject framework adoption without demonstrated benefit.
3. **Discover new jobs and capabilities.** Explore glanceable instrument interfaces, decision replay/alternative analysis, adaptive learning, relational knowledge, and offline-first distribution. Rank by player outcome and feasibility; use source-grounded tests, not an idea count. Prototype only candidates that can discriminate.
4. **Converge or stop.** Review tradeoffs and actual evidence. Recommend retain, selective transfer, a new standalone product, or further investigation. Do not migrate or publish until separately authorized.

First-wave effort cap: one small fixture, two interaction modes, at most one additional framework implementation initially, no paid resources, no external services, no copied artwork. Time-box external reading to the sources necessary for the next decision. Later phases are conditional; expand detail only after evidence.

## Direction change (owner, 2026-12-16)

The lab now stands on its own and builds its own version of the site with new and unfamiliar tools. Research continues alongside. It does not change `deadlock` or `deadlock_testing` (the testing fork the owner expects to replace `deadlock`). The site lives in [site/](site/README.md), on branch `site-v0`. Its first tools are SQLite in the browser (WebAssembly + FTS5), Svelte 5 + Vite, and an installable offline app. Its search is judged against the testing fork on fresh held-out sets.

## Current continuation

Updated 2026-12-16 at incumbent `ae48aa4` (app and data unchanged at main `8b36027`).

| DONE criterion | Status | Evidence |
|---|---|---|
| Incumbent behavior reproduced at a pinned revision | Met | Incumbent `check.py` 0 failures; `browser_check.py` PASS at 1440 and 390 px via file://; real search UI driven in [exp. 03](experiments/search-heldout/README.md); load and memory in [exp. 05](experiments/distribution-cost/README.md) |
| Native, compiled and one structurally distinct approach compared | Partly met | Native vs compiled met at small scale ([exp. 04](experiments/native-vs-compiled/README.md)). The zero-input card was only counted (clicks, words), not compared with search on frozen tasks. Missing: a same-task comparison with human or modelled timing |
| Same frozen tasks and data for two or more prototypes | Partly met | Held-out 60-query set across 5 designs (exp. 03); synthetic lookup across 3 implementations (exp. 04). No human timings |
| Beyond-website candidate tested or rejected | Partly met | Live feed or overlay rejected on documented grounds (authority, 60–90 s delay). No non-website surface was prototyped or tested. Missing: one tested candidate, such as a second-screen glance card |
| Recommendation with cost, downside, uncertainty, next step | Drafted, revised after review | [Discovery](research/capability-discovery-2026-12-16.md#recommendation-provisional-pending-independent-review) |
| Independent challenge before adoption | In progress | First review: CHANGES REQUIRED, over-claims fixed. Re-review of the fixed head pending |

Provisional direction: retain the incumbent; no framework earned adoption. Candidate directions: ranking by purpose (C7 accepted on a fresh set; modest gain, upper bound, not transferred) and honest editorial labelling (raw guidance is about 95% editorial). Empirical outcome data is pre-registered and waits on network permission. Offer the measured search fix (best-match row plus strict typo fallback) as an optional small transfer.

Owner decisions (delegated 2026-12-16 to the operator's lean): (a) match-data trial approved by the owner's in-chat delegation, blocked by the network allowlist; (b) search fix transferred as a draft PR, awaiting merge; (c) lighter offline copy declined for now.

Round 3 results (2026-12-16; experiments pre-registered, owner decisions delegated in chat):
- The search fix was transferred as draft [deadlock#142](https://github.com/BigCatMellow/deadlock/pull/142). Review found exact glossary terms overridden (13/153); fixed to 0/153, and the real build matches the lab's prediction.
- C7 purpose ranking passed its pre-registered criteria on fresh set 3 (intent 0→10/30, +1 nonsense false positive, exact names kept), but gave wrong-only answers to 4 of 30 real needs. Not transferred.
- Two AI raters gave raw guidance the same set of labels per string (their splits differed: 53 vs 51 claims), but 50 of 53 claims are editorial, so the test has low power.
- The lighter offline copy was declined.
- The match-data trial is pre-registered and blocked by the network allowlist.

Next eligible work: run experiment 08 once `api.deadlock-api.com` and `assets.deadlock-api.com` are allowed; a human check of labelled purpose rows. Human timing and human raters remain outside what this lab can run alone. GitHub PRs own candidate revision and review state. Parent remains open until independent challenge.
