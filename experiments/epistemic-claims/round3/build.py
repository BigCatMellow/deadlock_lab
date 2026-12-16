"""Round 3: raw incumbent guidance strings, unsplit and unreworded, for independent split-and-label.

Usage: python build.py <incumbent_checkout>  -> writes strings.json
Sample: heroes sorted by id, index % 3 == 1 (no overlap with round 1's every-7th sample from index 0
except where noted in the output), their `loop` and `counter` strings verbatim.
"""
import json, sys
from pathlib import Path
H = sorted(json.loads((Path(sys.argv[1]) / "src/data/heroes.json").read_text()), key=lambda h: h["id"])
round1 = {h["id"] for h in H[::7]}
rows = []
for n, h in enumerate(H):
    if n % 3 == 1:
        for f in ("loop", "counter"):
            rows.append({"id": f"s{len(rows)+1:02d}", "hero": h["name"], "field": f, "text": h[f]})
(Path(__file__).parent / "strings.json").write_text(json.dumps(rows, indent=1))
print(len(rows), "strings;", "overlap with round 1 heroes:", sorted({r["hero"] for r in rows} & {h["name"] for h in H[::7]}))
