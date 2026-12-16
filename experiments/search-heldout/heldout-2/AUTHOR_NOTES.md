# Author notes (heldout2)

**Method.** I read only heroes.json (44 heroes, 176 abilities) and items.json (173 items). I printed every effect line and wrote the queries by hand, as a player would type them. /tmp/h2/verify.py checks that every id exists, that the counts are right, and that targets and acceptable never overlap.

**Ground truth.** An item is a target only when its `effect` text directly supports the need. Items that partly support it are `acceptable`. Hero abilities appear mostly as `acceptable`, because they only help if you play that hero. Notes name the near misses, such as "anti heal" returning healing items.

**Weaknesses.** One person judged relevance. Some effects are vague (for example "exact effect unverified"), and I left those out even where the real game would count them. Some intent queries have a single target. The negatives "revive teammate" and "see through walls" are close to real effects.
