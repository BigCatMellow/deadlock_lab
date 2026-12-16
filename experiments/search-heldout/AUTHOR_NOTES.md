# Held-out query set: author notes

**Method.** Written only from `heroes.json` and `items.json`, before seeing any search code or earlier query set. 60 queries: exact 10, misspelling 12, partial 8, synonym 8, intent 7 + intent-unsupported 1, ambiguous 5, negative 9.

**Ground truth.** A target is the record a player clearly wants, judged from its name, `effect` or `tags` text. For example, "anti heal" maps to the items tagged `anti heal`. Related but weaker records are acceptable, including the hero who owns an ability. Partials were checked for prefix uniqueness and negative terms were grepped to confirm they are absent. A script confirmed every id exists, no id is both target and acceptable, and negatives have no targets.

**Weaknesses.**
- Synonym mappings ("cdr", "invis", "bullet armor", "hs") rest on my sense of player slang.
- The target/acceptable split in intent queries is a judgement call.
- Negatives such as "flash" (close to Flask) and "x" penalize lenient fuzzy matching.
- Data not checked against the live game.
- Small set, so per-category scores vary a lot.
