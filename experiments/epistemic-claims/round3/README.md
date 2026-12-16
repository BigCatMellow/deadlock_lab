# Round 3 — independent split-and-label of raw guidance

Pre-registered in [PREREG.md](PREREG.md) (commit `54041ed`, before rating). The input was 30 verbatim hero `loop`/`counter` strings. Two blind AI raters each split them into claims and labelled each claim with the unchanged rubric ([rater_a.json](rater_a.json), [rater_b.json](rater_b.json), [agreement.json](agreement.json)).

| Measure | Result | Pre-set bar |
|---|---:|---:|
| Mean Jaccard of class sets per string | 1.00 | ≥ 0.80 |
| Qualifying classes | editorial only (30/30 strings for both; kappa undefined, raw agreement 100%) | kappa ≥ 0.60, or 100% raw if undefined |
| Trivial "all editorial" baseline Jaccard | 0.95 (both) | raters must exceed it |
| Claims produced | 53 vs 51 (mean difference 0.13 per string) | descriptive |

**Pre-registered verdict: met.** The raters agreed on every string, including the same three non-editorial claims: two hypotheses (s12, s16) and one mechanic (s18).

How much this shows: little about labelling, a lot about the content. The raw guidance is about 95% editorial (50 of 53 claims), so a rater that calls everything advice almost matches. The margin over the trivial baseline rests on 3 claims. The test has low power to show that people can label mixed content.

Substantive finding: the incumbent's hero guidance is almost entirely editorial advice, with very few checkable mechanics or tested hypotheses. A first epistemic layer could simply mark it "editorial guidance". Separating verifiable claims matters more for item effects and for the research docs than for these strings.

Limits: AI raters only; one string type; low class diversity.
