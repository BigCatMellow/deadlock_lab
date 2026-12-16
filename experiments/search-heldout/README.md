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
| C5 post-hoc: C2 + any-term fallback | 39 | 36 | 1.26 | 5 | 10/10 | 11/12 | 1/7 |

`scores.json` also contains C6 (purpose ranking). It was run on this set only as a code smoke test before pre-registration, so it is not evidence here; see the [second held-out set](heldout-2/README.md). C5 was added after independent review as a control for intent queries. It drops scikit-learn stop words ([stopwords.json](stopwords.json)) and matches any remaining term. It was specified after the results were seen, so it is exploratory. It is also a weak test: it runs only when C2 shows nothing, matches all record text rather than tags only, and lists heroes first on ties.

Observations:

- **The incumbent's main ranking cost is group order, not misspelling.** Heroes are listed before items and abilities, so an exact item name such as "Healbane" or "Extra Stamina" can sit after up to five hero rows that mention it in builds. Only 3 of 10 exact names were the first row.
- C1 fixes that with no dependency and no new false positives. C2 also recovers 11 of 12 misspellings. Its one new false positive is "flash" → "Lash", which shows as a suggestion. The fixed one-edit rule misses the double error "ethreal shfit".
- The libraries add recall but also false positives. Their fallback runs on every empty result, and MiniSearch's `fuzzy 0.2` was a chosen value, not a default. The false positives therefore belong to this wrapper and these settings, not to the libraries in general. Fuse returned something for every negative. Tuning would need a new held-out set.
- **Intent is unsolved by every design (≤2/7).** Item tags do describe some purposes ("anti heal", "mobility escape"). Matching every query word fails on words like "their" and "getting". Matching any word (C5) adds no intent hits and 3 more false positives, because hero text mentions many items and effects. What is missing is ranking by purpose, not just more matching. The diagnosis is still a hypothesis.
- The incumbent's single-character query "x" lists dozens of records (pre-existing).

## Attention cost ([klm.py](klm.py), [klm.json](klm.json))

This is a model-based argument, not a measurement. The Keystroke-Level Model uses M 1.35 s and K 0.28 s and excludes alt-tab and errors. With those values, even Ctrl+K, one character and Enter take 2.47 s, so **no typed lookup can fit a 2 s glance by construction**. Found lookups model at 3.0 s minimum and a 4.4–5.0 s median. Adding the time to read only the target name (238 wpm, [Brysbaert 2019](https://reader.ku.edu/sites/reader/files/2024-01/How%20many%20words%20do%20we%20read%20per%20minute%20(1).pdf)) gives a 4.8–5.5 s median. Every lookup is within the 12 s whole-task limit of the driving guidance used as an analogy. Better ranking saves about one keystroke (~0.3 s).

So the difference between typed lookup and a zero-input card lies in input and alt-tab, not in passing a 2 s test. A zero-input card also needs reading time ([experiment 06](../knowledge-audit/README.md)). Whether either is acceptable mid-fight is a human-timing question this lab has not measured.

## Decision

- **Trial transfer candidate (owner authority needed):** C2, a best-match row plus the strict typo fallback. It is dependency-free and about 20 lines. Evidence: top1 9→36/50 on held-out queries, with one extra labelled suggestion as a false positive. Before transfer: a second held-out set, a real-UI implementation behind the existing tests, and a check of the guide/glossary groups.
- **Transferred (2026-12-16, owner delegated to the operator's lean):** C2 is implemented in the companion as draft [deadlock#142](https://github.com/BigCatMellow/deadlock/pull/142). It is not merged. [transfer_check.py](transfer_check.py) drives that build's real UI: set 1 gives top1 36/50, found 39, negative false positives 2/10; set 2 gives top1 10/40, found 11, false positives 0/10. Both match the lab's C2 prediction exactly. The guide/glossary prerequisite was then checked: 13/153 glossary terms typed exactly were overridden by a different best match (e.g. AP → Apollo). That was fixed in the PR, and [glossary_check.py](glossary_check.py) now gives 0/153, with set 1–3 numbers unchanged. One existing test was adjusted because the first Escape on an item row closes its tooltip.
- **Reject for now:** Fuse.js and MiniSearch in this wrapper and these settings (false positives); re-test only if the corpus or intent needs grow.
- **Redirect:** intent queries likely need ranking by purpose (hypothesis; see the [capability discovery](../../research/capability-discovery-2026-12-16.md)).

Limits:
- One author and 60 queries, with small categories. The author saw the indexed tag text, which may inflate found rates.
- The query author, operator and raters are all models from one vendor.
- Queries, designs and results were committed together, so pre-specification cannot be verified from history alone.
- Guide and glossary rows are never targets. For example, "too much spirit damage" shows a relevant "Combat and counterbuying" chapter but is scored as a miss. Excluding guide and glossary rows from negative false positives changes no current count.
- No human timings.
