# Held-out set 4: author notes

**Method.** I read only heroes.json (44 heroes, 176 abilities) and items.json (173 items). I wrote 50 queries the way a player types: 30 intent, 10 exact and 10 negative. A script (/tmp/h4/verify.py) confirmed that every id exists, that the category counts are right, and that no target is also listed as acceptable.

**Ground truth.** A record is a target only when its `effect` text directly supports the need. Records that partly or loosely help are listed as acceptable. Abilities are targets only when no item covers the need ("find enemies hiding"). Exact queries share words or substrings with other records (Healing Rite, Grapple, Flying Slash, Kinetic Dash) so they test ranking. Negatives name lexical traps in their notes.

**Weaknesses.** One author made every judgement. Many effects are vague ("check trigger", "unverified"), so their boundaries are subjective. Ranking depth is not specified. Negatives that name other games' items (for example Infinity Edge) could fairly map to a similar Deadlock item.
