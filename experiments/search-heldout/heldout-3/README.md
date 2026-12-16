# Third held-out set — test of pre-registered C7

Set: [queries.json](queries.json) (sha256 `be60955f…c557`), 50 queries: 30 intent, 10 exact, 10 negative. A fresh agent wrote it after C7 was frozen ([PURPOSE-C7.md](../PURPOSE-C7.md), commit `4a45a85`). The author got the same filtered input as set 2 (no item tags, no hero advice) and, this time, no example phrases ([notes](AUTHOR_NOTES.md)). Real-UI incumbent rows: [ui_incumbent.json](ui_incumbent.json), 0 page errors. Scores: [scores.json](scores.json).

| Design | Intent found / top1 (of 30) | Exact top1 | Negative FP |
|---|---:|---:|---:|
| Incumbent | 0 / 0 | 3/10 | 0/10 |
| C2 (transferred as deadlock#142) | 0 / 0 | 10/10 | 0/10 |
| C5 post-hoc any-term | 2 / 1 | 10/10 | 6/10 |
| C6 (rejected on set 2) | 11 / 7 | 10/10 | 1/10 |
| **C7 pre-registered** | **10 / 6** | **10/10** | **1/10** |
| C3 MiniSearch wrapper | 9 / 4 | 9/10 | 7/10 |
| C4 Fuse wrapper | 5 / 1 | 10/10 | 10/10 |

## Pre-registered verdict: C7 accepted

| Criterion vs C2 | Result | Pass |
|---|---|---|
| Intent found-rate +25 points | 0% → 33% | yes |
| ≤ 1 extra negative false positive | 0 → 1 ("reduce fall damage" → resistance items) | yes |
| Exact-name top1 not lowered | 10 → 10 | yes |

## Reading

- **Wrong answers to real needs:** the pre-registered false-positive count covered only nonsense queries. On real intent queries, C7 showed only wrong items (no target and nothing acceptable) for 4 of 30. Examples: "enemy keeps meleeing me" → Crushing Fists, Lifestrike, Melee Charge; "spirit burst one shots me" → Cold Front, Arctic Blast. So 10 helpful against 4 confidently wrong. The verdict stands as pre-registered, but the gain comes with real misdirection.

- The gain is modest: two thirds of the intent queries still fail. Examples are "keep getting cc locked", "my abilities are always on cooldwn", "hp regen to stay in lane" and "get around the map quicker". Slang, abbreviations and typos inside needs are the main misses.
- C7 did not find more intents than C6 on this set (10 vs 11). Its fixes protect exact names, which C6 broke on set 2, and polarity. "heal my teamates" now returns healing items instead of anti-heal, though at position 3.
- 10/30 is an upper bound: the author read the effect text that C7 scores.
- Lean on transfer: **not yet.** A wrong confident answer ("reduce fall damage" → armour items) costs more in a guidance tool than in name lookup. If transferred, purpose rows should be labelled as suggestions ("Items for this need"). Transfer after one human check of the labelled rows, or after a fourth fresh set.
