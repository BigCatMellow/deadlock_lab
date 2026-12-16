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

## Current continuation

See [first experiment](experiments/lookup/README.md) for the active bounded task and next action. GitHub PRs own candidate revision and review state; update this roadmap at meaningful trajectory boundaries only. Do not mark parent DONE from repository initialization.
