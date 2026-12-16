# Pre-registration: lab site search vs the testing fork on a fresh set (frozen before set 4 exists)

Frozen system: `src/lib/search.js` at the commit that adds this file, with `DEFAULTS = { orFallback: false, needCoverage: 0.5 }`. Variant V2 was chosen on spent sets 1–3 ([tune_variants.mjs](tests/tune_variants.mjs); output below).

| Variant (sets 1–3 together) | Found /130 | Top1 | Negative FP /30 | Intent found /67 | Intent wrong-only |
|---|---:|---:|---:|---:|---:|
| V0 (OR fallback, no coverage) | 95 | 77 | 13 | 36 | 20 |
| V1 (no OR) | 87 | 75 | 4 | 29 | 9 |
| **V2 (no OR, coverage ≥ 0.5)** | 81 | 70 | 4 | 23 | 3 |

Addendum after review: `tune_variants.mjs` also prints V3 (no OR, coverage ≥ 0.67): 66 found, 63 top1, 2 negative FP, 8 intent, 1 wrong-only. It prints V4 (OR, coverage ≥ 0.5): 99 found, 74 top1, 13 negative FP, 40 intent, 18 wrong-only. V4 found the most but had the most false positives.

Set 4 is written by a fresh agent from the same filtered input as sets 2–3: 30 intent, 10 exact and 10 negative queries.

Systems measured through each real UI:
- the lab site (`tests/heldout_eval.py`);
- the testing fork `BigCatMellow-Archive/deadlock_testing` as it is (`experiments/search-heldout/ui_eval.py` + `score.cjs`, design "incumbent"), at the commit recorded with the results.

Acceptance, fixed now. The lab site search is accepted if, on set 4:
1. its found count is ≥ the testing fork's;
2. exact-name top1 is 10/10;
3. negative false positives are ≤ 2/10;
4. intent wrong-only answers are ≤ 3/30.
