"""Rebuild the filtered input given to the heldout-2 author (no item tags, no hero advice/build text).
Usage: python make_author_input.py <incumbent_checkout> <out_dir>"""
import json, sys
from pathlib import Path
root, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
H = json.loads((root / "src/data/heroes.json").read_text()); I = json.loads((root / "src/data/items.json").read_text())
json.dump([{"id": h["id"], "name": h["name"], "role": h["role"], "abilities": [{"id": a["id"], "name": a["name"], "effect": a["effect"]} for a in h["abilities"]]} for h in H], open(out / "heroes.json", "w"), indent=1)
json.dump([{"id": i["id"], "name": i["name"], "category": {"Orange": "Weapon", "Green": "Vitality", "Purple": "Spirit"}.get(i["color"], i["color"]), "tier": i["tier"], "effect": i["effect"]} for i in I], open(out / "items.json", "w"), indent=1)
