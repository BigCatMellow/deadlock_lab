"""Keystroke-Level Model estimate of keyboard lookup time per design (expert, error-free).

Operators (Card, Moran & Newell): M=1.35 s mental preparation, K=0.28 s average keystroke.
Method per query: M, Ctrl+K (2K), type query (len K), ArrowDown x position (K each), Enter (K).
Excludes alt-tab, system response and errors. Only queries whose target was shown.
Also reports a lower bound with reading only the target name at 238 wpm (Brysbaert 2019 silent reading, non-fiction).
Note: M + Ctrl+K + 1 char + Enter = 2.47 s, so any typed lookup exceeds 2 s by construction of the model.
Usage: python klm.py scores.json
"""
import json, sys, statistics
M, K = 1.35, 0.28
WPS = 238 / 60
d = json.load(open(sys.argv[1]))
out = {}
for design in d["summary"]:
    rows = [r for r in d["rows"] if r["design"] == design and r["pos"] > 0]
    t = [M + 2*K + len(r["q"])*K + r["pos"]*K + K for r in rows]
    tr = [x + len(r["shown"][r["pos"]-1].split(":", 1)[1].split()) / WPS for x, r in zip(t, rows)]
    out[design] = {"n": len(t), "median_s": round(statistics.median(t), 2), "min_s": round(min(t), 2), "under_2s": sum(x <= 2.0 for x in t),
                   "median_with_name_read_s": round(statistics.median(tr), 2), "under_12s_with_name_read": sum(x <= 12.0 for x in tr)}
print(json.dumps(out, indent=1))
