# Experiment 09 — Which checks catch the mistakes agents make?

Pre-registered in [PREREG.md](PREREG.md) (commit `f726092`, before the bugs existed). A separate agent wrote 20 realistic planted bugs ([mutations.json](mutations.json)) without seeing any tests or check configuration. [run.py](run.py) applied each bug alone to a fresh copy of the lab site and ran every check ([results.json](results.json), 11 minutes in total; the clean copy passed every check first).

## Result

| | Bugs caught (of 20) |
|---|---:|
| Old checks (build, unit tests, browser smoke) | 4 |
| All checks | 17* |
| Missed by the old checks but caught by a new one | **11 of 16 (69%)** |

\*Counting the provenance pin, which fails on any data change. Excluding it, 15 of 20 were caught: the five missed are listed below.

Per check, the number of bugs it caught (one bug can be caught by several):

| Check | Caught | Kind of bug it caught |
|---|---:|---|
| Screenshot comparison (new) | 8 | Wrong order on the team card, swapped labels, hidden dropdown, wrong bar colour, broken pages |
| TypeScript type check (new) | 5 | Wrong property names, a prop renamed in one place only, a wrong JSON field |
| Data contracts + foreign keys (new) | 3 | Typo'd item id, tier out of range, missing field |
| Query test (new) | 2 | Wrong column in SQL; a data change that emptied a purpose |
| Browser smoke (old) | 3 | Broken hero pages, wrong search order |
| Unit tests (old) | 2 | Threat-rule change, need-ranking order |
| Build (old) | 0 | — |

**Verdict as pre-registered: keep.** 69% is well above the 30% bar. Every new check caught at least one bug, and none raised a false alarm (screenshots: 10 clean runs, 0 failures).

## What got through, and what was done about it

| Bug | Why nothing caught it | Response |
|---|---|---|
| m13: build items linked to `#/items/` (falls back to home) | No check followed links | Smoke test now opens every in-app link on a hero and an item page. **Caught on re-run** ([posthoc_missed.json](posthoc_missed.json)) |
| m18: Haze's build lists one item twice | Valid shape | Data contract now forbids an item twice in one build. **Caught on re-run** |
| m20: Toxic Bullets moved from Weapon to Spirit | A valid value, just wrong | No automatic check can know this. New [diff_db.py](../../site/data/diff_db.py) lists every changed fact between two data builds for a person to review: it reports `item toxic-bullets: category 'Weapon' → 'Spirit'` |
| m04: enemy picker refuses a 6th hero | Logic with no test or screenshot covering it | Not fixed. Needs a behaviour test of the picker; writing it now would only test the planted bug |
| m06: the `limited` flag inverted in the build | Nothing shows or tests that flag | The diff report would list 173 changed items on the next data update |

The re-runs after the fixes are post-hoc: they show that the new guards work, not how often they would catch fresh bugs.

## What this means for agent-built code

- Type checking and screenshots carried most of the gain. They catch the slips agents make most often: a name changed in one place but not another, and a UI that runs fine but looks wrong.
- Data needs two kinds of protection: contracts for broken shape, and a human-readable change list for values that are wrong but valid.
- Logic that no test or screenshot looks at stays unprotected. More layers do not fix that; a test per behaviour that matters does.

Limits: 20 bugs from one AI author; one codebase; each layer's catch depends on what its tests happen to cover.
