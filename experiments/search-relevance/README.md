# Experiment 02 — Search relevance on the incumbent corpus

## Decision and scope

Do not develop a universal search feature as if it were absent. The existing companion already implements it, including Ctrl/Cmd+K, grouped matches, reasons, recent queries and keyboard navigation. This corrects the first experiment's assumed novelty; retain that synthetic prototype as a test harness, not evidence of a missing feature.

Accountable owner: current lab operator. Scope: read-only incumbent inspection, reduced-corpus algorithm comparison, and research in this directory. No production edits, installs or adoption. Acceptance for this probe: pin exact input blobs, identify exclusions, retain executable evaluator and query-level results, and state what would falsify the proposed improvement. Independent review and a real UI trial are required before recommending adoption.

## Pinned reality (2026-12-15)

[Companion revision ae48aa488d6f88175b0580865e0a3bd2bbc330e5](https://github.com/BigCatMellow/deadlock/tree/ae48aa488d6f88175b0580865e0a3bd2bbc330e5), resolved using main-to-main comparison. Inspected these source files:

- [src/index.html lines 2454–2455, 2491, 2506, 2520–2521](https://github.com/BigCatMellow/deadlock/blob/ae48aa488d6f88175b0580865e0a3bd2bbc330e5/src/index.html#L2454): 2,628 lines, 333,645 characters; normalization and all-term substring match, hero/item text, search modal and shortcut. This is character count, not delivered transfer size.
- [usability.js lines 437–479](https://github.com/BigCatMellow/deadlock/blob/ae48aa488d6f88175b0580865e0a3bd2bbc330e5/src/features/usability.js#L437): effective grouped search by hero, item, ability, guide, glossary; first five matches per group, expandable; keyboard arrow navigation. Results are derived in source order, not relevance-sorted.
- [tests/build.py](https://github.com/BigCatMellow/deadlock/blob/ae48aa488d6f88175b0580865e0a3bd2bbc330e5/tests/build.py): inlines scripts and styles; creates content-addressed hosted assets and self-contained offline file. [Existing hosted checks](https://github.com/BigCatMellow/deadlock/blob/ae48aa488d6f88175b0580865e0a3bd2bbc330e5/tests/web_build_check.py) cover routing, assets, audio and offline download. These checks are present, not executed by this lab.
- Data: 44 heroes, 173 items, 176 abilities (393 derived records). Exact blobs and revision recorded in [results.json](results.json). No data files copied into the lab.

## Experiment and observations

[probe.cjs](probe.cjs) compares the incumbent's all-term substring rule on hero/item/ability records (excluding weapon feel enrichment, guide, glossary and full UI) with a dependency-free alternative. Exact and prefix name matches move ahead of other matches within each group. Only when **no literal matches exist in this reduced corpus**, a normalized name of at least five characters can receive a labeled suggestion for a single insertion, deletion, substitution or adjacent transposition. No auto-selection, no numeric advice or inferred mechanic.

The 17 deliberately selected diagnostic cases consist of eight exact names, six typo/partial names and three no-match controls. This is an exploratory, author-selected set, not a held-out validation set. Results executed in the connector JS environment against fetched JSON from the pinned revision. Rank is within the intended result group. These numbers are not incumbent end-to-end UI metrics.

| Measure | Reduced baseline | Candidate |
| --- | ---: | ---: |
| Exact cases first in intended group | 8/8 | 8/8 |
| Typo/partial cases first in intended group | 1/6 | 6/6 |
| All target cases first (also top five) | 9/14 | 14/14 |
| No-match controls remain empty | 3/3 | 3/3 |

Five recovered cases are Paradx, Wriath, Healbnae, Active Relod and Sleep Daggr. Time Wal already matches the baseline. All exact cases already ranked first; this set does **not** demonstrate value from exact-name promotion. Full search may surface unrelated glossary/guide matches and suppress a fallback; ambiguity and false-positive risks remain untested beyond three weak negatives. The candidate is not a synonym engine or intent model.

Reproduce locally with the pinned companion checked out separately, without changing it:

```sh
node experiments/search-relevance/probe.cjs ../deadlock
```

The runner rejects mismatched data Git blob hashes. Compare rows to results.json. Reproduced 2026-12-16: Node 22.23.5 against a fresh clone at the pinned revision, blob guards passed, and all 17 output rows are identical to results.json. Full-UI behaviour and an independent held-out set are in [experiment 03](../search-heldout/README.md); that experiment supersedes this probe's within-group rank metric. No browser timings, user timings, full incumbent UI test, independent review or performance claims.

## External capability scan

Primary docs checked 2026-12-15; recheck versions/licensing before trial.

| Alternative | Documented capability | Disposition |
| --- | --- | --- |
| Retain native matcher | Pinned source above | Default; existing feature is substantial. |
| Small native suggestion fallback | This probe | Investigate; low dependency cost but strict fallback misses cases when unrelated literal results exist. |
| [Fuse.js](https://www.fusejs.io/api/options.html) | Fuzzy matching with configurable threshold and field weights | Candidate for broader relevance, not needed solely to repair five examples. Check long-field location sensitivity, false positives, package cost. |
| [MiniSearch](https://lucaong.github.io/minisearch/index.html) | In-memory full-text index, prefix/fuzzy matching, field boosts | Candidate when corpus grows or ranking requires a real index. Measure index size/startup, retrieval quality, offline packaging. |
| [Pagefind](https://pagefind.app/docs/) | Static build-time page index with browser search | Defer to a separate documentation/knowledge corpus use case. Chunked assets conflict with direct-file packaging until proven otherwise. |

## Decision and continuation

Retain existing universal search as baseline; **trial**, not adopt, conservative typo suggestions. Freeze an independent query set with misspellings, ambiguous short names, negative near-matches, synonyms, ability/hero overlap, patch renames and intent queries. Have a reviewer specify acceptable result groups and test cases before comparing. Add real UI measurements and confirm useful results, not just top rank. Compare native, Fuse or MiniSearch only if those cases justify complexity. Separate architecture evaluation from search ranking. A source-level improvement cannot justify a rewrite.

## Friction and recovery

- Initial discovery treated an existing capability as novel; pinned source inspection corrected it. Mechanical countermeasure for next experiments: list incumbent source/behavior and evidence before scoring novelty; if absent or unknown label accordingly. Do not import the old implementation.
- Git DNS and direct file navigation remained blocked on retry 2026-12-15 (git ls-remote: could not resolve github.com; Chromium ERR_BLOCKED_BY_ADMINISTRATOR for exact first-experiment HTML blob bf7c80ed8aa692311de2e3ec84d2a241b342d662). No bypass attempted. Resolved 2026-12-16 in a new environment: git clone and Chrome file:// navigation both worked.
