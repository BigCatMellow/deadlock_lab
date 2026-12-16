"""Extract a small, deterministic claim sample from the pinned incumbent for epistemic classification.

Usage: python extract.py <incumbent_checkout> > claims.json
Sample: the 5 threat-detection rules, the 11 threat->item answers, those items' effect text,
and every 7th hero's counter advice (sorted by id). Each claim keeps its source path and git blob.
"""
import json, re, subprocess, sys
from pathlib import Path
root = Path(sys.argv[1])
def blob(p): return subprocess.run(["git", "-C", str(root), "rev-parse", "ae48aa488d6f88175b0580865e0a3bd2bbc330e5:" + p], capture_output=True, text=True).stdout.strip()
ta = "src/features/threat-answer.js"; src = (root / ta).read_text()
threats = [dict(zip(("id", "name", "why", "items"), (m[0], m[1], m[2], re.findall(r"'([^']+)'", m[3])))) for m in re.findall(r"\{ id: '(\w+)', name: '([^']+)', color: '[^']+', why: '([^']+)', items: \[([^\]]+)\] \}", src)]
assert len(threats) == 5, threats
rules = {"heal": "A hero brings the Healing threat when tagged Healing.",
         "gun": "A hero brings the Gunfire threat when their build mix is at least 35% weapon, or they are tagged Gunplay with at least 25% weapon.",
         "spirit": "A hero brings the Spirit threat when their build mix is at least 45% spirit.",
         "stun": "A hero brings the Stuns threat when tagged Control.",
         "dive": "A hero brings the Divers threat when tagged Assassin."}
for k in rules: assert ("'" + k + "'") in src
items = {i["name"]: i for i in json.loads((root / "src/data/items.json").read_text())}
heroes = sorted(json.loads((root / "src/data/heroes.json").read_text()), key=lambda h: h["id"])
claims = []
for t in threats:
    claims.append({"text": rules[t["id"]], "source": ta})
for t in threats:
    for it in t["items"]:
        claims.append({"text": f"{it} answers an enemy team's {t['name']} threat ({t['why'].lower()}).", "source": ta})
for t in threats:
    for it in t["items"]:
        claims.append({"text": f"{it}: {items[it]['effect']}", "source": "src/data/items.json"})
for h in heroes[::7]:
    claims.append({"text": f"Against or as {h['name']}: {h['counter']}", "source": "src/data/heroes.json"})
for n, c in enumerate(claims, 1):
    c["id"] = f"c{n:02d}"; c["blob"] = blob(c["source"])
print(json.dumps({"revision": "ae48aa488d6f88175b0580865e0a3bd2bbc330e5", "claims": claims}, indent=1))
