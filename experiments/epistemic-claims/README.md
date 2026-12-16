# Experiment 07 — Can incumbent guidance be classified by kind of claim?

Question: before building a per-claim epistemic layer ([discovery candidate 1](../../research/capability-discovery-2026-12-16.md)), can two independent raters reliably say what kind of claim each statement is?

Method: [extract.py](extract.py) takes a deterministic 34-claim sample from the pinned incumbent ([claims.json](claims.json)). The sample has the 5 threat-detection rules, the 11 threat→item answers, those 11 items' effect text, and every 7th hero's counter advice. Each claim keeps its source path and blob. The [rubric](RUBRIC.md) was frozen before rating. Two raters on different models (Sonnet, Haiku) saw only the rubric and the claim text, not the sources or each other. [agreement.py](agreement.py) computes Cohen's kappa.

Result ([agreement.json](agreement.json)):

| Subset | Claims | Agreement | Kappa |
|---|---:|---:|---:|
| All | 34 | 68% | 0.41 |
| Atomic claims (rules, item effects, hero advice) | 23 | 100% | — |
| Compound "X answers threat Y (effect)" | 11 | 0% | — |

Every disagreement is one of the 11 compound claims. Each of those joins an editorial pairing (this item answers this threat) to a mechanic (what the item does). Rater A labelled them editorial and rater B labelled them mechanic, and both raters flagged the ambiguity themselves.

Decision: a labelled-string layer is **rejected**, because it cannot be classified reliably. An **atomic typed-edge layer is supported**: item → effect (mechanic, patch-sensitive) and threat → answered-by → item (editorial). Labels then attach to edges. Nothing in this sample was empirical or a patch value, so all of the incumbent's buying advice in the sample is editorial.

Limits: 34 claims; AI raters only; this measures whether a *kind* of claim can be classified, not whether it is true. The next test should use human raters and a larger sample that includes the learning content.
