# Experiment 07 — Can incumbent guidance be classified by kind of claim?

Question: before building a per-claim epistemic layer ([discovery candidate 1](../../research/capability-discovery-2026-12-16.md)), can two independent raters reliably say what kind of claim each statement is?

Method: [extract.py](extract.py) takes a deterministic 34-claim sample from the pinned incumbent ([claims.json](claims.json)). The sample has the 5 threat-detection rules, the 11 threat→item answers, those 11 items' effect text, and every 7th hero's counter advice. Each claim keeps its source path and blob. The [rubric](RUBRIC.md) was frozen before rating. Two raters on different models (Sonnet, Haiku) saw only the rubric and the claim text, not the sources or each other. [agreement.py](agreement.py) computes Cohen's kappa.

Result ([agreement.json](agreement.json)):

| Subset | Claims | Agreement | Kappa |
|---|---:|---:|---:|
| All | 34 | 68% | 0.41 |
| Source blocks c01–05, c17–34 (post-hoc split) | 23 | 100% | — |
| Source block c06–16 "X answers threat Y (effect)" (post-hoc split) | 11 | 0% | — |

Every disagreement is one of the 11 compound claims. Each of those joins an editorial pairing (this item answers this threat) to a mechanic (what the item does). Rater A labelled them editorial and rater B labelled them mechanic. The split matches source blocks exactly, so block-level labelling cannot be ruled out.

Decision: **hypothesis, not supported finding.** Compound strings got inconsistent labels. Classifying atomic typed edges (item → effect as mechanic, threat → answered-by → item as editorial) might fix that, but no edge was rated.

Independent review raised four confounds:
- The atomic and compound subsets match the source blocks exactly.
- Rater A gave one reason per block, which suggests labelling by block.
- `extract.py` built the compound strings itself by joining fields the incumbent already stores as threat→item edges.
- Hero advice (c28–c34) mixes in mechanics but was counted as atomic.

Only 2 of the 6 classes were used. Next test: shuffle the order, fix the subsets in advance, rate edges directly, include patch-value and hypothesis items, and use human raters.

Limits: 34 claims; AI raters only; this measures whether a *kind* of claim can be classified, not whether it is true. The next test should use human raters and a larger sample that includes the learning content.

## Round 2

The pre-registered rerun on 42 shuffled atomic claims gave kappa 0.97, with both AI raters at or above 97.6% agreement with the operator key ([round2](round2/README.md)). The operator wrote each class in its own sentence template, so the wording cues the class. Independent review found that a five-rule keyword classifier also scores 41/42. The result therefore cannot tell recognising the kind of claim from recognising the template, and labelling raw guidance remains unproven.
