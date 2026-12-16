# Round 2 pre-registration (committed before any rating)

Change from round 1:
- Atomic statements only. Threat→item edges are written as one editorial statement, and item effects as separate statements.
- All five substantive classes are present: editorial 14, mechanic 11, patch-value 8, empirical 4, hypothesis 5.
- Order is shuffled with a fixed seed, so source blocks are interleaved.
- The operator's expected class for each claim is in [key.json](key.json), written before rating.
- The [rubric](../RUBRIC.md) is unchanged.

Raters: two AI models (Sonnet, Haiku), each blind to the key, the sources and the other rater. Human raters are not available to this lab; that limit stays open.

Acceptance, fixed in advance: atomic typing is supported if Cohen's kappa between raters is ≥ 0.60 and each rater agrees with the key on ≥ 80% of claims. Otherwise it is not supported, and the disagreeing classes are reported.
