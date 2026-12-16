# Fourth held-out set — lab site vs the testing fork (pre-registered)

Set: [queries.json](queries.json) (sha256 `801bdb8c…`), 50 queries: 30 intent, 10 exact, 10 negative. A fresh agent wrote it from the filtered input. The lab site's search and the criteria were committed before the set was committed ([PREREG-SET4.md](../../../site/PREREG-SET4.md), commit `4245570`); git shows only that order, not wall-clock times ([notes](AUTHOR_NOTES.md)).

Measured through each real UI:
- the lab site build: [lab_site.json](lab_site.json), from `site/tests/heldout_eval.py`;
- the testing fork `BigCatMellow-Archive/deadlock_testing` at `c422dba`, as is: [ui_testing.json](ui_testing.json) and [scores_testing.json](scores_testing.json), design "incumbent".

| | Lab site | Testing fork |
|---|---:|---:|
| Found (of 40) | **14** | 10 |
| Right result first | 13 | 10 |
| Exact-name top1 (of 10) | 10 | 10 |
| Negative false positives (of 10) | 0 | 1 |
| Need queries found (of 30) | 4 | 0 |
| Need queries with only wrong answers | 1 | 2 |

## Pre-registered verdict: accepted

All four criteria hold: found ≥ testing (14 ≥ 10); exact top1 10/10; negative false positives 0 ≤ 2; wrong-only need answers 1 ≤ 3.

## Fairness of the comparison (from independent review)

The fork shows Guide and Glossary rows that the lab site doesn't have. The scoring never counts those rows as targets, which is harsh on the fork: "my abilities are always on cooldown" gets a guide chapter, and "shoot faster" gets the Weapon glossary entry. They are also left out of its false-positive count, which is lenient. Crediting the fork with the three such queries gives at most 13 found, against the lab site's 14, so the verdict holds.

After review, the search got accessibility and edge-case fixes (long queries are capped; "not followed by" words are no longer treated as purpose words). The set 4 result is unchanged ([lab_site_after_review.json](lab_site_after_review.json)), and set 4 is now spent.

## Reading

- Both systems handle names well. The lab site finds more and is no worse on false positives (0 vs 1 of 10), but only 4 of 30 need queries are found. On the tuning sets 2 and 3 the same code found 18 of 60, so the tuning sets flattered it.
- Most misses show nothing at all: "shoot faster", "how to run faster", "tanks are way too beefy", "make my spells hit harder". The coverage rule keeps wrong answers rare (1/30) at the cost of silence. Word matching against short effect text appears to be near its limit.
- The next tool to try is meaning-based (embedding) search, which matches "shoot faster" to "fire rate" without word overlap. It needs a small model from huggingface.co, which this session's network settings block.
