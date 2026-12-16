# Experiment 03 — Held-out search evaluation on the real incumbent UI

## Question and scope

Does a ranking change improve the incumbent's real global search on queries the lab did not write? Read-only: the incumbent is loaded from a separate checkout and is never edited. Accountable owner: current lab operator. No production change is proposed here; transfer to the incumbent needs separate owner authority.

## Method

- **Held-out set:** [queries.json](queries.json) (sha256 `23793aa2…dc8639`), 60 queries written by a separate agent that saw only `heroes.json` and `items.json`. It did not see any search code, the earlier 17 cases or any results ([author notes](AUTHOR_NOTES.md)). Categories: exact 10, misspelling 12, partial 8, synonym 8, intent 7 (+1 intent-unsupported), ambiguous 5, negative 9. Same model family as the operator, so independence is partial.
- **Incumbent:** [ui_eval.py](ui_eval.py) opens `dist/Deadlock_Companion.html` at revision `ae48aa488d6f88175b0580865e0a3bd2bbc330e5` over `file://`, blocks network, types each query into the real Ctrl+K dialog and records the visible rows in order (first five per group). Output: [ui_incumbent.json](ui_incumbent.json), 0 page errors, Chrome 158.
- **Candidates:** [score.cjs](score.cjs). They were specified before the held-out results were inspected, and they reuse the incumbent's visible rows unchanged:
  - C1: one "best match" row above the groups (exact normalized name, else first name prefix). No dependency.
  - C2: C1 plus the probe's strict typo fallback (one edit, query ≥5 chars, only when nothing else matches). No dependency.
  - C3: MiniSearch 7.2.0 top hit as the best-match row, and its top five when nothing matches (`prefix`, `fuzzy 0.2`, name boost 2).
  - C4: Fuse.js 7.5.0, same shape, library default threshold.
- **Metrics:** found = a target is visible; top1 = a target is the first row; position = ArrowDown presses from the input; negative FP = a hero/item/ability row that is not acceptable shows for a negative or unsupported query.

Reproduce: `python ui_eval.py ../deadlock queries.json ui_incumbent.json`, then `node score.cjs ../deadlock <dir with minisearch@7.2.0 and fuse.js@7.5.0 installed> > scores.json`, then `python klm.py scores.json`.

## Results ([scores.json](scores.json))

| Design | Found /50 | Top 1 /50 | Mean presses | Negative FP /10 | Exact top1 | Misspelling found | Intent found |
|---|---:|---:|---:|---:|---:|---:|---:|
| Incumbent | 27 | 9 | 2.44 | 1 | 3/10 | 0/12 | 1/7 |
| C1 best match | 28 | 25 | 1.36 | 1 | 10/10 | 0/12 | 1/7 |
| C2 best match + typo | 39 | 36 | 1.26 | 2 | 10/10 | 11/12 | 1/7 |
| C3 MiniSearch | 39 | 35 | 1.23 | 6 | 10/10 | 10/12 | 1/7 |
| C4 Fuse.js | 42 | 38 | 1.29 | 10 | 10/10 | 12/12 | 2/7 |

Observations:

- **The incumbent's main ranking cost is group order, not misspelling.** Heroes are listed before items and abilities, so an exact item name such as "Healbane" or "Extra Stamina" can sit after up to five hero rows that mention it in builds. Only 3 of 10 exact names were the first row.
- C1 fixes that with no dependency and no new false positives. C2 also recovers 11 of 12 misspellings. Its one new false positive is "flash" → "Lash", which shows as a suggestion. The fixed one-edit rule misses the double error "ethreal shfit".
- The libraries add recall but also false positives at documented settings. Fuse returned something for every negative. Thresholds could be tuned, but that would need a new held-out set.
- **Intent is unsolved by every design (≤2/7).** "keep getting stunned" or "stop their healing" fail because the record text does not describe purposes. This is a knowledge-representation gap, not a ranking gap.
- The incumbent's single-character query "x" lists dozens of records (pre-existing).

## Attention cost ([klm.py](klm.py), [klm.json](klm.json))

A Keystroke-Level Model estimate (M 1.35 s, K 0.28 s; excludes alt-tab, reading and errors) gives a fastest found lookup of 3.0 s and a median of 4.4–5.0 s for every design. No query is under 2 s. Better ranking saves about one keystroke (~0.3 s). The driver-distraction guidance used as an analogy limits single glances to 2 s and a whole task to 12 s. Typed search therefore belongs to learning and between-fight use, not to glances during a fight, whichever ranking is used.

## Decision

- **Trial transfer candidate (owner authority needed):** C2, a best-match row plus the strict typo fallback. It is dependency-free and about 20 lines. Evidence: top1 9→36/50 on held-out queries, with one extra labelled suggestion as a false positive. Before transfer: a second held-out set, a real-UI implementation behind the existing tests, and a check of the guide/glossary groups.
- **Reject for now:** Fuse.js and MiniSearch at default settings (false positives); re-test only if the corpus or intent needs grow.
- **Redirect:** intent queries need purpose data (see the [capability discovery](../../research/capability-discovery-2026-12-16.md)).

Limits: one author, 60 queries, small categories; no human timings; KLM is a model estimate for expert users, not a measurement.
