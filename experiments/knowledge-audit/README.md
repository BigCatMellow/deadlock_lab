# Experiment 06 — Incumbent knowledge provenance and in-match glance audit

Read-only, revision `ae48aa488d6f88175b0580865e0a3bd2bbc330e5`. These scripts count structure. They do not judge whether the game advice is correct.

## Provenance ([audit.py](audit.py) → [results.json](results.json))

| Measure | Count |
|---|---:|
| Hero loop/counter guidance strings | 88 (32 start with an imperative, 30 contain a hedge word) |
| Build-stage item recommendations | 396 |
| Ability effect strings | 176 (4 say to consult the tooltip) |
| Records with a wiki URL | 44 heroes, 173 items, 0 abilities |
| Records with a verification date | 6 of 173 items (`statsVerifiedOn` 2026-12-08) |
| Per-claim source, patch, certainty or evidence class | 0 |

Finding: provenance is recorded per record (a URL), not per claim. Verified mechanics, patch-dependent values, editorial build advice and strategic hypotheses share the same plain strings. The interface cannot tell them apart. The incumbent's threat-answer documentation labels its rules "rule of thumb, not verified matchup advice", but that label lives in documentation, not in the data the interface reads.

## In-match glance ([glance_probe.py](glance_probe.py) → [glance.json](glance.json))

The incumbent's "what should I buy against this team" answer took 8 clicks to set a six-hero enemy team (once, before or early in the match). After that the answer is a 17-word card at y = 608 px in an 860 px window, so it is visible without scrolling. This is the right shape for in-match use: the input happens before the match and the answer is one glance with no input. A typed lookup never reaches that shape (see [experiment 03](../search-heldout/README.md#attention-cost-klmpy-klmjson)).

Limits: one viewport, one team, word counts only; no reading-time or eye-tracking data.
