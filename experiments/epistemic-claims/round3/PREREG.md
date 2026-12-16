# Round 3 pre-registration (committed before any rating)

Question: can people (here, AI raters) independently split **raw** incumbent guidance into atomic claims and label them consistently? This answers round 2's gap, where the operator did the splitting and wording.

Input: [strings.json](strings.json), 30 verbatim `loop`/`counter` strings ([build.py](build.py)). Raters are two AI models (Sonnet, Haiku), blind to each other, using the unchanged [rubric](../RUBRIC.md) and [TASK.md](TASK.md).

Metrics ([score.py](score.py)), per string, comparing the set of classes each rater used:
- mean Jaccard similarity of the two class sets;
- for each class that either rater used in ≥ 5 strings, Cohen's kappa on "string contains this class";
- descriptive only: mean absolute difference in the number of claims per string.

Trivial baseline: label every string {editorial}. Its Jaccard against each rater is reported, so agreement can be judged against "everything is advice".

Acceptance, fixed in advance: splitting and labelling raw guidance is supported if mean Jaccard ≥ 0.80, every qualifying class has kappa ≥ 0.60, and the raters' mutual Jaccard exceeds both raters' Jaccard with the trivial baseline. A qualifying class with undefined kappa (one rater used it in every string) counts as a failure unless raw agreement on it is 100%.
