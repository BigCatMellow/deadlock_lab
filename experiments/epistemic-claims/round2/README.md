# Round 2 — atomic claims, all classes, shuffled

Pre-registered in [PREREG.md](PREREG.md) (commit `e8de751`, pushed before any rating). [build.py](build.py) writes 42 atomic claims from the pinned incumbent: 14 editorial, 11 mechanic, 8 patch-value, 4 empirical, 5 hypothesis. The order is shuffled with a fixed seed, and the operator key is in [key.json](key.json). Two blind AI raters (Sonnet, Haiku) used the unchanged rubric.

Result ([agreement.json](agreement.json)):

| Measure | Result | Pre-set bar |
|---|---:|---:|
| Cohen's kappa between raters | 0.968 | ≥ 0.60 |
| Rater A agreement with the key | 100% | ≥ 80% |
| Rater B agreement with the key | 97.6% | ≥ 80% |

The one disagreement was r06, "standing between a weakened opponent and the wave restricts their income when it is safe to do so". The key and rater A said hypothesis; rater B said editorial.

Decision: **pre-registered bars met; the test cannot discriminate.** The verdict as registered was "supported", and both bars were met. The raters matched the key, and the shuffle removes round 1's block-order confound. But each class used an operator-written sentence template, and independent review found that a five-rule keyword classifier scores 41/42 against the key, the same as rater B. Agreement can come from recognising templates, so this does not show that the kind of claim in raw guidance can be labelled reliably.

What this does not show: that **splitting** guidance into atomic statements is reliable. The operator did that split and also wrote the wording ("is a good purchase when…"), and the wording cues the class. The judgement therefore moved from labelling to splitting and writing.

Next test, if this direction is pursued: give two people the same raw incumbent strings and have each split them independently, then compare the splits. The raters here were AI models from one vendor; human raters are still untested.
