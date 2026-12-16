# Held-out set 3: author notes

**Method.** I read only heroes.json (44 heroes, 176 abilities) and items.json (173 items). I wrote 50 queries the way a player might type them: 30 intent, 10 exact, 10 negative. The intent queries use slang ("cc", "ganked", "melts") and typos ("teamates", "cooldwn", "headshts"), and I kept their wording away from the item names on purpose. /tmp/h3/verify.py checks that all 207 referenced ids exist.

**Ground truth.** An item goes in targets only when its `effect` text directly states the need. Items that only partly or indirectly help, and abilities that fit, go in acceptable. Exact queries include substring cases: Leech vs Leech Therapy, Stalker vs Stalker's Mark, Rend vs Spirit Rend.

**Weaknesses.** The effect text is short and sometimes marked "unverified", so I left those legendaries out of every list. Where targets and acceptable split is a judgement call. A few negatives ("fall damage", "fishing rod") are close to real effects, which makes them deliberately strict.
