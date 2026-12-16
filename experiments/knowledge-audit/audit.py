"""Audit how the incumbent's player-facing guidance records provenance and certainty (read-only).

Usage: python audit.py <incumbent_checkout>  -> prints JSON. Counts fields, not truth.
"""
import json, re, sys, subprocess
from pathlib import Path
root = Path(sys.argv[1])
def blob(p): return subprocess.run(["git", "-C", str(root), "hash-object", str(root / p)], capture_output=True, text=True).stdout.strip()
H = json.loads((root / "src/data/heroes.json").read_text()); I = json.loads((root / "src/data/items.json").read_text())
PROV = {"source", "sources", "patch", "verified", "confidence", "evidence", "updated", "date", "citation", "statsVerifiedOn"}
hedge = re.compile(r"\b(consider|may|might|if |plausible|rule of thumb|consult|approximate|editorial|check)\b", re.I)
imper = re.compile(r"^(take|buy|use|add|invest|prioriti[sz]e|avoid|keep|play|create|apply|close|fight|maintain|pressure|enter|track|shoot|save)\b", re.I)
guidance = [(h["id"], k, h[k]) for h in H for k in ("loop", "counter") if h.get(k)]
stages = sum(len(s["items"]) for h in H for s in h["stages"])
out = {
  "blobs": {"heroes": blob("src/data/heroes.json"), "items": blob("src/data/items.json")},
  "hero_fields": sorted({k for h in H for k in h}), "item_fields": sorted({k for i in I for k in i}),
  "per_record_provenance_fields": sorted((({k for h in H for k in h} | {k for i in I for k in i}) & PROV)),
  "records_with_url": {"heroes": sum(bool(h.get("url")) for h in H), "items": sum(bool(i.get("url")) for i in I), "abilities_with_url": 0},
  "items_with_stats": sum(bool(i.get("stats")) for i in I),
  "items_statsVerifiedOn_values": sorted({str(i.get("statsVerifiedOn")) for i in I if i.get("statsVerifiedOn")}),
  "items_with_statsVerifiedOn": sum(bool(i.get("statsVerifiedOn")) for i in I),
  "guidance_strings_loop_counter": len(guidance),
  "guidance_imperative": sum(bool(imper.match(t.strip())) for _, _, t in guidance),
  "guidance_with_hedge_word": sum(bool(hedge.search(t)) for _, _, t in guidance),
  "build_stage_item_recommendations": stages,
  "abilities_effect_strings": sum(len(h["abilities"]) for h in H),
  "abilities_flagged_uncertain": [h["id"] + "/" + a["id"] for h in H for a in h["abilities"] if re.search(r"consult|tooltip|unknown|exact behavior", a["effect"], re.I)],
}
print(json.dumps(out, indent=1))
