# Second held-out set — test of pre-registered C6 purpose ranking

Set: [queries.json](queries.json) (sha256 `59154e1a…56bb`), 50 queries: 30 intent, 10 exact, 10 negative. A fresh agent wrote it after C6 was frozen ([PURPOSE.md](../PURPOSE.md), commit `a777186`). The author saw hero names and roles, ability names and effects, and item names, categories, tiers and effects. They did not see item tags, hero advice text, the search code or the earlier sets ([notes](AUTHOR_NOTES.md); the filtered input is reproducible with [make_author_input.py](make_author_input.py)). One example phrase in the author's brief ("stop the stuns") overlaps the threat vocabulary C6 uses.

Incumbent rows: [ui_incumbent.json](ui_incumbent.json) (real UI, file://, 0 page errors). Scores: [scores.json](scores.json), from `node ../score.cjs <incumbent> <libs> queries.json ui_incumbent.json`.

| Design | Intent found / top1 (of 30) | Exact top1 (of 10) | Negative FP (of 10) |
|---|---:|---:|---:|
| Incumbent | 1 / 0 | 4 | 0 |
| C2 best match + typo | 1 / 0 | 10 | 0 |
| C5 post-hoc any-term | 6 / 2 | 10 | 5 |
| **C6 pre-registered purpose** | **13 / 10** | **9** | **1** |
| C3 MiniSearch wrapper | 11 / 10 | 9 | 6 |
| C4 Fuse wrapper | 11 / 5 | 10 | 10 |

## Pre-registered verdict: C6 rejected

| Criterion (fixed in advance) | Result | Pass |
|---|---|---|
| Intent found-rate ≥ C2 + 25 points | 3% → 43% (+40) | yes |
| ≤ 1 extra negative false positive | 0 → 1 ("fall damage" → resistance items) | yes |
| Exact-name top1 not lowered | 10 → 9 | **no** |

As pre-registered, C6 is rejected and the purpose direction is downgraded from "most promising" to "has a signal and known defects".

**Disclosure:** the defect behind the failed criterion was visible before pre-registration. On set 1, C6's smoke test had already dropped exact top1 from 10 to 8. The operator printed only totals and did not notice, so PURPOSE.md omits it. The failure on this set should have been expected.

## Diagnosis (post-hoc; not evidence for a fix)

- **Ordering:** purpose rows are placed above an exact best match. "Spirit Lifesteal" fell to position 4 behind spirit-defence items.
- **Polarity:** the threat words cannot tell defending from helping. "heal my team" and "heal up between fights" returned anti-heal items.
- **Coverage:** no purpose words exist for movement speed, hit points, duration or range. "move faster", "more hp", "my spells end too fast" and "snipe from far away" all missed.
- **Stemmer:** "stunned" becomes "stunn" and "meleed" becomes "mele", so they miss "stun" and "melee".
- **Typos inside intent:** "lifesteel" and "cooldwon" missed, because the typo fallback only checks names.

Still notable: intent found-rate rose from 1/30 to 13/30 with one false positive and no dependency. Treat 13/30 as an upper bound. The author read the effect text that C6 scores, and in 11 of the 13 hits a query term appears in the hit item's effect text (independent review). MiniSearch reached 11/30 but with 6 false positives.

Next step, if pursued: a variant that keeps an exact best match on top and separates "against enemy" from "for me" purposes. It must be pre-registered and tested on a third set written fresh; this set is now spent.

Limits: one AI author; a single 30-query intent sample (one query is about 3 points); no human timing.
