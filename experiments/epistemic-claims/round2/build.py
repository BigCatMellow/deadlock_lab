"""Round 2: atomic claims only, all classes represented, shuffled, operator key fixed before rating.

Usage: python build.py <incumbent_checkout>  -> writes claims.json (rater view) and key.json (operator key).
Sources: threat-answer.js (threat->item edges), items.json (effects, stats), and the incumbent's own research docs
(credit study results; strategic-thinking/foundations hypotheses), paraphrased to one atomic statement each.
"""
import json, random, re, sys
from pathlib import Path
root = Path(sys.argv[1]); here = Path(__file__).parent
src = (root / "src/features/threat-answer.js").read_text()
threats = re.findall(r"\{ id: '(\w+)', name: '([^']+)', color: '[^']+', why: '([^']+)', items: \[([^\]]+)\] \}", src)
items = {i["name"]: i for i in json.loads((root / "src/data/items.json").read_text())}
claims = []
for _, name, _, its in threats:
    for it in re.findall(r"'([^']+)'", its):
        claims.append(("editorial", f"{it} is a good purchase when the enemy team brings {name.lower()}.", "src/features/threat-answer.js"))
for _, name, _, its in threats:
    for it in re.findall(r"'([^']+)'", its):
        claims.append(("mechanic", f"{it}: {items[it]['effect']}", "src/data/items.json"))
stats = [(n, v, l) for n, i in items.items() if i.get("stats") for v, l in i["stats"]][:8]
for n, v, l in stats:
    claims.append(("patch-value", f"{n} gives {v} {l.lower()}.", "src/data/items.json"))
for text in ["A hero brings the Healing threat when tagged Healing.",
             "A hero brings the Spirit threat when their build mix is at least 45% spirit.",
             "A hero brings the Divers threat when tagged Assassin."]:
    claims.append(("editorial", text, "src/features/threat-answer.js"))
for text in ["In the Deadlock Night Shift 6 APAC grand final, Team Focus recorded 67 kills and 202 assists.",
             "In all three Deadlock series examined, the winning team averaged more players credited per kill.",
             "In game five of the 2024 League of Legends Worlds final, Faker had credit on 10 of T1's 12 kills.",
             "The 36 Deadlock player-series rows in the study cover 304 team kills."]:
    claims.append(("empirical", text, "docs/moba-research/credit/README.md"))
for text in ["Earning souls from trooper waves while restricting the opponent's souls can matter as much as getting kills.",
             "Cutting off an enemy reinforcement route can create a numbers advantage without earning any kill credit.",
             "Clearing a wave before shopping creates time for another action.",
             "Standing between a weakened opponent and the wave restricts their income when it is safe to do so.",
             "A team can collect many assists in a few crowded fights and still take many isolated picks."]:
    claims.append(("hypothesis", text, "docs/moba-coaching + docs/moba-research"))
random.Random(20261216).shuffle(claims)
rows = [{"id": f"r{n:02d}", "text": t} for n, (_, t, _) in enumerate(claims, 1)]
key = [{"id": f"r{n:02d}", "expected": k, "source": s} for n, (k, _, s) in enumerate(claims, 1)]
(here / "claims.json").write_text(json.dumps(rows, indent=1)); (here / "key.json").write_text(json.dumps(key, indent=1))
print(len(rows), {k: sum(c[0] == k for c in claims) for k in sorted({c[0] for c in claims})})
