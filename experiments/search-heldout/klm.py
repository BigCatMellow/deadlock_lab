"""Keystroke-Level Model estimate of keyboard lookup time per design (expert, error-free).

Operators (Card, Moran & Newell): M=1.35 s mental preparation, K=0.28 s average keystroke.
Method per query: M, Ctrl+K (2K), type query (len K), ArrowDown x position (K each), Enter (K).
Excludes alt-tab, system response, reading the result, and errors. Only queries whose target was shown.
Usage: python klm.py scores.json
"""
import json, sys, statistics
M, K = 1.35, 0.28
d = json.load(open(sys.argv[1]))
out = {}
for design in d["summary"]:
    t = [M + 2*K + len(r["q"])*K + r["pos"]*K + K for r in d["rows"] if r["design"] == design and r["pos"] > 0]
    out[design] = {"n": len(t), "median_s": round(statistics.median(t), 2), "min_s": round(min(t), 2), "under_2s": sum(x <= 2.0 for x in t)}
print(json.dumps(out, indent=1))
