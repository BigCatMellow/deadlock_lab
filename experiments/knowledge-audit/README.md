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

The incumbent's "what should I buy against this team" answer took 8 clicks to set a six-hero enemy team (once, before or early in the match). After that the answer is a card at y = 608 px in an 860 px window, so it is visible without scrolling. Its 17 tokens include hero initials and a "Bought" button, and about 11 are words to read.

At 238 wpm, reading all 11 words takes about 2.8 s. Reading the item name alone takes about 0.5 s. So the card avoids input at the moment of use, but it passes a 2 s glance only if the player reads the item name and skips the rest. That is a design hypothesis for a test with people (make the answer readable in one fixation), not an established fact. Typed lookup adds input on top of reading ([experiment 03](../search-heldout/README.md#attention-cost-klmpy-klmjson)).

Limits: one viewport, one team, word counts only; no reading-time or eye-tracking data.
