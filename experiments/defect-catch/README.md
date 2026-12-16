# Experiment 09 — Which checks catch the mistakes agents make?

Pre-registered in [PREREG.md](PREREG.md) (commit `f726092`, before the bugs existed). A separate agent wrote 20 realistic planted bugs ([mutations.json](mutations.json)) without seeing any tests or check configuration. [run.py](run.py) applied each bug alone to a fresh copy of the lab site and ran every check ([results.json](results.json), 11 minutes in total; the clean copy passed every check first).

## Result

| | Bugs caught (of 20) |
|---|---:|
| Old checks (build, unit tests, browser smoke, and the old data build) | **5** |
| All checks | 17* |
| Missed by the old checks but caught by a new one | **10 of 15 (67%)** |

\*Counting the provenance pin, which fails on any data change. Excluding it, 15 of 20 were caught: the five missed are listed below.

**Corrections after independent review.**
- The runner left out the old data build as a baseline layer. Independent review showed it already failed on m17 (a missing field), so the old checks catch 5, not 4. The first version of this README said 4 and 69%.
- The bug author could read `data/build_db.py`, which holds the foreign keys and CHECK constraints, so m15–m17 were partly aimed at checks the author could see. Excluding them, the new checks catch 8 of the 13 the old checks miss (62%).
- m12 was caught by svelte-check's unused-CSS warning, not by a type error. That is the same tool, but a different reason.
- The reviewer re-ran 7 catches (m01–m03, m05, m12, m14, m19). Each failed on the page or test the bug affects, none for an unrelated reason.

Per check, the number of bugs it caught (one bug can be caught by several):

| Check | Caught | Kind of bug it caught |
|---|---:|---|
| Screenshot comparison (new) | 8 | Wrong order on the team card, swapped labels, hidden dropdown, wrong bar colour, broken pages |
| TypeScript / svelte-check (new) | 5 | Wrong property names, a prop renamed in one place only, a wrong JSON field; one unused-CSS warning (m12) |
| Data contracts + foreign keys (new) | 3 | Typo'd item id, tier out of range, missing field |
| Query test (new) | 2 | Wrong column in SQL; a data change that emptied a purpose |
| Browser smoke (old) | 3 | Broken hero pages, wrong search order |
| Unit tests (old) | 2 | Threat-rule change, need-ranking order |
| Build (old) | 0 | — |

**Verdict as pre-registered: keep.** 67% (62% without the bugs aimed at visible constraints) is well above the 30% bar. Every new check caught at least one bug. None raised a false alarm on this machine: screenshots passed 10 of 10 clean runs and 3 of 3 in review. The committed [visual_clean_runs.log](visual_clean_runs.log) was recorded after the review, with the bundled font; the 10 runs before PREREG were not logged.

## What got through, and what was done about it

| Bug | Why nothing caught it | Response |
|---|---|---|
| m13: build items linked to `#/items/` (falls back to home) | No check followed links | Smoke test now opens every in-app link on a hero and an item page. **Caught on re-run** ([posthoc_missed.json](posthoc_missed.json)) |
| m18: Haze's build lists one item twice | Valid shape | Data contract now forbids an item twice in one build. **Caught on re-run** |
| m20: Toxic Bullets moved from Weapon to Spirit | A valid value, just wrong | No automatic check can know this. New [diff_db.py](../../site/data/diff_db.py) lists every changed fact between two data builds for a person to review: it reports `~ item ('toxic-bullets',): category 'Weapon' → 'Spirit'` |
| m04: enemy picker refuses a 6th hero | Logic with no test or screenshot covering it | Not fixed. A behaviour test of the picker would catch it; it should be written as part of testing the picker, not aimed at this bug |
| m06: the `limited` flag inverted in the build | Nothing shows or tests that flag | The diff report would list 173 changed items on the next data update |

The re-runs after the fixes are post-hoc: they show that the new guards work, not how often they would catch fresh bugs.

## What this means for agent-built code

- Type checking and screenshots carried most of the gain. They catch the slips agents make most often: a name changed in one place but not another, and a UI that runs fine but looks wrong.
- Data needs two kinds of protection: contracts for broken shape, and a human-readable change list for values that are wrong but valid.
- Logic that no test or screenshot looks at stays unprotected. More layers do not fix that; a test per behaviour that matters does.

## Screenshot comparison only works on one machine setup

The baselines are Linux + Chrome 158 renders. In review, forcing a different system font made all 8 fail with no code change (about 3% of pixels), while real catches differed by only about 1%, so loosening the tolerance would hide bugs. Since the review, the site bundles its own font (Inter, OFL-1.1), so system fonts no longer matter. The OS and browser still do: run `npm run visual` on Linux with Chrome (e.g. Playwright's Linux container), or regenerate the baselines on a new machine before trusting them there.

Limits: 20 bugs from one AI author; one codebase; each layer's catch depends on what its tests happen to cover.
