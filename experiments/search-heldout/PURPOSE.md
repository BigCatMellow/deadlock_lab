# Pre-registration: C6 purpose ranking (frozen before the second held-out set is written)

Hypothesis: intent queries ("what helps against X") fail because nothing ranks items by what they do, not because purpose words are missing from the data.

Design C6, implemented in [score.cjs](score.cjs) at the commit that adds this file:
- Query terms: normalize, drop scikit-learn stop words, light suffix stemming (-ing, -ed, -es, -s with length guards).
- Score each **item** only (heroes are excluded because their text lists many items and effects): +2 per query term in the item's tags, +1 per term in its effect text, and +3 per term matching a threat's name or "why" words in the incumbent's `threat-answer.js`, for items listed as that threat's answers.
- Show the top 3 items scoring ≥2 as rows above the C2 output (best-match row + strict typo fallback), deduplicated. If no item scores ≥2, the output is C2 unchanged.
- Fixed thresholds: ≥2 and top 3. They will not be changed after the second set is seen.

Note: C6 was also run on the first held-out set before this commit, as a smoke test of the code: found 42/50, top-1 37/50, negative false positives 2/10. That set's intent queries were already seen by the operator, so this is not evidence.

Acceptance, set in advance, on the second set (heldout-2/):
- C6 must raise intent found-rate over C2 by at least 25 percentage points.
- It must add no more than 1 negative false positive over C2.
- It must not lower exact-name top-1.

If any criterion fails, C6 is rejected and the purpose-index direction is downgraded.

Addendum (after the test, from independent review): the set-1 smoke test had already dropped exact top1 from 10 to 8. The operator saw only totals, so the note above leaves this out. The criteria and code above were not changed.
