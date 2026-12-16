# Pre-registration: C7 purpose ranking (frozen before heldout-3 is written)

C7 is C6 ([PURPOSE.md](PURPOSE.md)) with four generic fixes taken from the [set-2 diagnosis](heldout-2/README.md). Set 2 is spent and is used only for design.

1. **Ordering:** if the query is exactly a name, that row stays first and purpose rows follow it.
2. **Stemmer:** "-eed" → "-ee" (meleed → melee), and a doubled final consonant is undone after stripping a suffix (stunned → stun).
3. **Polarity:** if the query has a self or ally word (my, me, i, team, teammates, ally, …) and no enemy word (they, their, them, enemy, against, stop, counter), the threat bonus is off and anti-heal items are excluded.
4. **Coverage:** the companion's own item-shop purposes (`shopPurposeOptions` in `usability.js`, blob `a6354550…`) add +2 per query term matching a purpose's label or pattern words, for items whose tags match that purpose.

Thresholds are unchanged (score ≥ 2, top 3). Code: `C7_prereg_purpose_fixed` in [score.cjs](score.cjs) at the commit that adds this file.

Smoke runs before freezing (spent sets, not evidence; all categories disclosed):
- Set 1: exact 10/10 top1; misspelling 11/11; partial 8/8; synonym found 4, top1 3; intent found 4, top1 3; ambiguous found 5, top1 4; negative false positives 2/10.
- Set 2: intent found 13, top1 9; exact 10/10 top1; negative false positives 1/10.

Acceptance on heldout-3, against C2 on the same set, fixed in advance:
- intent found-rate ≥ C2 + 25 points;
- at most 1 extra negative false positive;
- exact-name top1 not lowered.

C7 is accepted only if all three hold. Otherwise it is rejected and the purpose direction stays downgraded.

Novelty correction: purpose facets already exist in the companion's item shop filter. The open question is ranking free text against them, not whether purposes exist.
