# Round 2 — atomic claims, all classes, shuffled

Pre-registered in [PREREG.md](PREREG.md) (commit `e8de751`, pushed before any rating). [build.py](build.py) writes 42 atomic claims from the pinned incumbent: 14 editorial, 11 mechanic, 8 patch-value, 4 empirical, 5 hypothesis. The order is shuffled with a fixed seed, and the operator key is in [key.json](key.json). Two blind AI raters (Sonnet, Haiku) used the unchanged rubric.

Result ([agreement.json](agreement.json)):

| Measure | Result | Pre-set bar |
|---|---:|---:|
| Cohen's kappa between raters | 0.968 | ≥ 0.60 |
| Rater A agreement with the key | 100% | ≥ 80% |
| Rater B agreement with the key | 97.6% | ≥ 80% |

The one disagreement was r06, "standing between a weakened opponent and the wave restricts their income when safe". The key and rater A said hypothesis; rater B said editorial.

Decision: **supported, in narrow form.** Once statements are atomic, their kind can be labelled reliably across all five classes, and the round-1 confound of labelling by source block is removed by the shuffle.

What this does not show: that **splitting** guidance into atomic statements is reliable. The operator did that split and also wrote the wording ("is a good purchase when…"), and the wording cues the class. The judgement therefore moved from labelling to splitting and writing.

Next test, if this direction is pursued: give two people the same raw incumbent strings and have each split them independently, then compare the splits. The raters here were AI models from one vendor; human raters are still untested.
