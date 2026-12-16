"""Show what changed in the game knowledge between two builds, for a person to review before accepting a data update.
Shape checks can't tell that "Toxic Bullets is now a Spirit item" is wrong; a reviewer reading this list can.
Usage: python data/diff_db.py <old.sqlite> <new.sqlite>   (exit code 1 if anything changed, 2 on a bad path)"""
import sqlite3, sys
from pathlib import Path
for p in sys.argv[1:3]:
    if not Path(p).is_file(): print(f"no such database: {p}"); sys.exit(2)
old, new = (sqlite3.connect(f"file:{Path(p).resolve()}?mode=ro", uri=True) for p in sys.argv[1:3])
TABLES = {"hero": "id", "ability": "id", "item": "id", "threat": "id", "purpose": "id", "claim": "subject_kind, subject_id, field, n",
          "build_stage": "hero_id, stage, pos", "hero_threat": "hero_id, threat_id", "threat_answer": "threat_id, pos", "item_purpose": "item_id, purpose_id"}
changed = 0
for t, key in TABLES.items():
    k = [c.strip() for c in key.split(",")]
    def rows(db):
        cols = [c[1] for c in db.execute(f"PRAGMA table_info({t})")]
        skip = {"id"} if t == "claim" else set()  # claim ids are row numbers, not identity
        out, count = {}, {}
        for r in db.execute(f"SELECT * FROM {t} ORDER BY rowid"):
            d = dict(zip(cols, r))
            if t == "claim":  # several claims can share subject and field (a threat's answers): number them in order
                g = (d["subject_kind"], d["subject_id"], d["field"]); d["n"] = count[g] = count.get(g, 0) + 1
            out[tuple(d[c] for c in k)] = {c: v for c, v in d.items() if c not in skip | {"n"}}
        return out
    a, b = rows(old), rows(new)
    for kk in sorted(set(a) | set(b), key=str):
        if kk not in b: print(f"- {t} {kk}: removed"); changed += 1
        elif kk not in a: print(f"+ {t} {kk}: added {b[kk]}"); changed += 1
        else:
            diffs = {c: (a[kk].get(c), b[kk].get(c)) for c in sorted(set(a[kk]) | set(b[kk])) if a[kk].get(c) != b[kk].get(c)}
            if diffs: print(f"~ {t} {kk}: " + "; ".join(f"{c} {x!r} → {y!r}" for c, (x, y) in diffs.items())); changed += 1
print(f"{changed} change(s)"); sys.exit(1 if changed else 0)
