"""Show what changed in the game knowledge between two builds, for a person to review before accepting a data update.
Shape checks can't tell that "Toxic Bullets is now a Spirit item" is wrong; a reviewer reading this list can.
Usage: python data/diff_db.py <old.sqlite> <new.sqlite>   (exit code 1 if anything changed)"""
import sqlite3, sys
old, new = (sqlite3.connect(p) for p in sys.argv[1:3])
TABLES = {"hero": "id", "ability": "id", "item": "id", "threat": "id", "purpose": "id",
          "build_stage": "hero_id, stage, pos", "hero_threat": "hero_id, threat_id", "threat_answer": "threat_id, pos", "item_purpose": "item_id, purpose_id"}
changed = 0
for t, key in TABLES.items():
    cols = [c[1] for c in new.execute(f"PRAGMA table_info({t})")]
    k = [c.strip() for c in key.split(",")]
    rows = lambda db: {tuple(r[cols.index(c)] for c in k): dict(zip(cols, r)) for r in db.execute(f"SELECT * FROM {t}")}
    a, b = rows(old), rows(new)
    for kk in sorted(set(a) | set(b), key=str):
        if kk not in b: print(f"- {t} {kk}: removed"); changed += 1
        elif kk not in a: print(f"+ {t} {kk}: added {b[kk]}"); changed += 1
        else:
            diffs = {c: (a[kk][c], b[kk][c]) for c in cols if a[kk][c] != b[kk][c]}
            if diffs: print(f"~ {t} {kk}: " + "; ".join(f"{c} {x!r} → {y!r}" for c, (x, y) in diffs.items())); changed += 1
print(f"{changed} change(s)"); sys.exit(1 if changed else 0)
