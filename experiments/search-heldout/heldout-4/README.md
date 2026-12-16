# Fourth held-out set — lab site vs the testing fork (pre-registered)

Set: [queries.json](queries.json) (sha256 `801bdb8c…`), 50 queries: 30 intent, 10 exact, 10 negative. A fresh agent wrote it from the filtered input after the lab site's search was frozen ([PREREG-SET4.md](../../../site/PREREG-SET4.md), commit `4245570`) ([notes](AUTHOR_NOTES.md)).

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
| Need queries with only wrong answers | 1 | — |

## Pre-registered verdict: accepted

All four criteria hold: found ≥ testing (14 ≥ 10); exact top1 10/10; negative false positives 0 ≤ 2; wrong-only need answers 1 ≤ 3.

## Reading

- Both systems handle names well. The lab site wins on need queries and on precision, but only 4 of 30 need queries are found. On the tuning sets (2 and 3) the same code found 23 of 60, so the tuning sets flattered it.
- Most misses show nothing at all: "shoot faster", "how to run faster", "tanks are way too beefy", "make my spells hit harder". The coverage rule keeps wrong answers rare (1/30) at the cost of silence. Word matching against short effect text appears to be near its limit.
- The next tool to try is meaning-based (embedding) search, which matches "shoot faster" to "fire rate" without word overlap. It needs a small model from huggingface.co, which this session's network settings block.
