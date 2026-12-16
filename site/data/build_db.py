"""Compile the companion's game knowledge into one SQLite database for the lab site.

Usage: python build_db.py <incumbent_checkout> <out.sqlite>
Reads the pinned incumbent revision (blobs verified), never edits it. Every row that carries guidance
also gets a `claim` with an epistemic class and a source blob, so the interface can say what kind
of statement it is showing. Search uses an FTS5 index (porter stemming, prefix indexes).
"""
import json, re, sqlite3, subprocess, sys
from pathlib import Path

REV = "ae48aa488d6f88175b0580865e0a3bd2bbc330e5"
PINNED = {"src/data/heroes.json": "59350f1fa400a6db2f7999ee7b716fa05f372b1e",
          "src/data/items.json": "e5801ea5e0dfd9f823e473765754a9f7d19bec20",
          "src/features/threat-answer.js": "db1c75bd5c24c993c7206cbcf4c67d837fb39ab2",
          "src/features/usability.js": "a635455030d6a93c46e3d2c4a673f420974782d7"}
root, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()

def blob(path):
    data = (root / path).read_bytes()
    import hashlib
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
import os
# LAB_ALLOW_UNPINNED=1 lets an experiment feed altered data through the other checks (experiments/defect-catch only).
if os.environ.get("LAB_ALLOW_UNPINNED") != "1":
    for p, sha in PINNED.items():
        assert blob(p) == sha, f"{p} is not the pinned revision"

heroes = json.loads((root / "src/data/heroes.json").read_text())
items = json.loads((root / "src/data/items.json").read_text())
ta = (root / "src/features/threat-answer.js").read_text()
threats = re.findall(r"\{ id: '(\w+)', name: '([^']+)', color: '[^']+', why: '([^']+)', items: \[([^\]]+)\] \}", ta)
assert len(threats) == 5
purposes = json.loads(subprocess.run(["node", "-e", "const u=require(process.argv[1]);console.log(JSON.stringify(u.shopPurposeOptions.filter(p=>p[0]).map(([id,l,r])=>[id,l,r.source])))", str(root / "src/features/usability.js")], capture_output=True, text=True, check=True).stdout)
CATEGORY = {"Orange": "Weapon", "Green": "Vitality", "Purple": "Spirit"}
sys.path.insert(0, str(Path(__file__).parent))
from models import validate
validate(heroes, items)

out.unlink(missing_ok=True)
db = sqlite3.connect(out)
db.executescript("""
PRAGMA page_size = 4096;
PRAGMA foreign_keys = ON;
CREATE TABLE source(path TEXT PRIMARY KEY, blob TEXT NOT NULL, revision TEXT NOT NULL);
CREATE TABLE hero(id TEXT PRIMARY KEY, name TEXT NOT NULL, role TEXT NOT NULL, weapon TEXT NOT NULL, weapon_class TEXT NOT NULL, mag INTEGER NOT NULL,
  mix_weapon INTEGER NOT NULL, mix_vitality INTEGER NOT NULL, mix_spirit INTEGER NOT NULL, tags TEXT NOT NULL, url TEXT NOT NULL);
CREATE TABLE ability(id TEXT PRIMARY KEY, hero_id TEXT NOT NULL REFERENCES hero(id), slot INTEGER NOT NULL, name TEXT NOT NULL, effect TEXT NOT NULL);
CREATE TABLE item(id TEXT PRIMARY KEY, name TEXT NOT NULL, category TEXT NOT NULL CHECK (category IN ('Weapon','Vitality','Spirit')), tier INTEGER NOT NULL CHECK (tier BETWEEN 1 AND 5),
  tags TEXT NOT NULL, effect TEXT NOT NULL, url TEXT NOT NULL, limited INTEGER NOT NULL);
CREATE TABLE build_stage(hero_id TEXT NOT NULL REFERENCES hero(id), stage INTEGER NOT NULL, label TEXT NOT NULL, pos INTEGER NOT NULL, item_id TEXT NOT NULL REFERENCES item(id));
CREATE TABLE threat(id TEXT PRIMARY KEY, ord INTEGER NOT NULL, name TEXT NOT NULL, why TEXT NOT NULL);
CREATE TABLE hero_threat(hero_id TEXT NOT NULL REFERENCES hero(id), threat_id TEXT NOT NULL REFERENCES threat(id));
CREATE TABLE threat_answer(threat_id TEXT NOT NULL REFERENCES threat(id), pos INTEGER NOT NULL, item_id TEXT NOT NULL REFERENCES item(id));
CREATE TABLE purpose(id TEXT PRIMARY KEY, label TEXT NOT NULL, pattern TEXT NOT NULL);
CREATE TABLE item_purpose(item_id TEXT NOT NULL REFERENCES item(id), purpose_id TEXT NOT NULL REFERENCES purpose(id));
-- kind: mechanic | patch-value | empirical | editorial | hypothesis | unknown (lab rubric)
CREATE TABLE claim(id INTEGER PRIMARY KEY, subject_kind TEXT NOT NULL, subject_id TEXT NOT NULL, field TEXT NOT NULL, text TEXT NOT NULL,
  kind TEXT NOT NULL CHECK (kind IN ('mechanic','patch-value','empirical','editorial','hypothesis','unknown')), verified INTEGER NOT NULL DEFAULT 0, source TEXT NOT NULL REFERENCES source(path));
CREATE VIRTUAL TABLE search USING fts5(kind UNINDEXED, ref UNINDEXED, name, body, tokenize='porter unicode61', prefix='2 3 4');
""")
for p, sha in PINNED.items():
    db.execute("INSERT INTO source VALUES(?,?,?)", (p, blob(p), REV))
by_name = {i["name"]: i["id"] for i in items}
for i in items:
    db.execute("INSERT INTO item VALUES(?,?,?,?,?,?,?,?)", (i["id"], i["name"], CATEGORY.get(i["color"], i["color"]), i["tier"], i["tags"], i["effect"], i["url"], int(bool(i.get("limited")))))
    db.execute("INSERT INTO claim(subject_kind,subject_id,field,text,kind,source) VALUES('item',?,?,?,?,?)", (i["id"], "effect", i["effect"], "mechanic", "src/data/items.json"))
    db.execute("INSERT INTO search VALUES('item',?,?,?)", (i["id"], i["name"], f"{i['tags']} {i['effect']} {CATEGORY.get(i['color'], '')}"))
for h in heroes:
    w, v, s = h["ratio"]
    db.execute("INSERT INTO hero VALUES(?,?,?,?,?,?,?,?,?,?,?)", (h["id"], h["name"], h["role"], h["weapon"], h["weaponClass"], h["mag"], w, v, s, ", ".join(h["tags"]), h["url"]))
    for field in ("loop", "counter"):
        db.execute("INSERT INTO claim(subject_kind,subject_id,field,text,kind,source) VALUES('hero',?,?,?,?,?)", (h["id"], field, h[field], "editorial", "src/data/heroes.json"))
    for n, a in enumerate(h["abilities"], 1):
        aid = f"{h['id']}/{a['id']}"
        db.execute("INSERT INTO ability VALUES(?,?,?,?,?)", (aid, h["id"], n, a["name"], a["effect"]))
        db.execute("INSERT INTO claim(subject_kind,subject_id,field,text,kind,source) VALUES('ability',?,?,?,?,?)", (aid, "effect", a["effect"], "mechanic", "src/data/heroes.json"))
        db.execute("INSERT INTO search VALUES('ability',?,?,?)", (aid, a["name"], f"{h['name']} {a['effect']}"))
    for sn, st in enumerate(h["stages"], 1):
        for pos, iid in enumerate(st["items"], 1):
            db.execute("INSERT INTO build_stage VALUES(?,?,?,?,?)", (h["id"], sn, st["label"], pos, iid))
    # Heroes are indexed by identity only (name, weapon, role, tags), not by the items their builds mention:
    # the lab found build text pushes heroes above the items a player typed.
    db.execute("INSERT INTO search VALUES('hero',?,?,?)", (h["id"], h["name"], f"{h['weapon']} {h['weaponClass']} {h['role']} {' '.join(h['tags'])}"))
for order, (tid, name, why, its) in enumerate(threats):
    db.execute("INSERT INTO threat VALUES(?,?,?,?)", (tid, order, name, why))
    for pos, nm in enumerate(re.findall(r"'([^']+)'", its), 1):
        db.execute("INSERT INTO threat_answer VALUES(?,?,?)", (tid, pos, by_name[nm]))
        db.execute("INSERT INTO claim(subject_kind,subject_id,field,text,kind,source) VALUES('threat',?,?,?,?,?)", (tid, "answer", f"{nm} answers {name.lower()}", "editorial", "src/features/threat-answer.js"))
# The incumbent's heroThreats rule (threat-answer.js), applied at build time. It is an editorial rule of thumb.
for h in heroes:
    w, _, s_ = h["ratio"]; tags = h["tags"]
    for tid, cond in (("heal", "Healing" in tags), ("gun", w >= 35 or ("Gunplay" in tags and w >= 25)),
                      ("spirit", s_ >= 45), ("stun", "Control" in tags), ("dive", "Assassin" in tags)):
        if cond: db.execute("INSERT INTO hero_threat VALUES(?,?)", (h["id"], tid))
assert "if (tags.includes('Healing')) out.push('heal');" in ta and "if (spirit >= 45) out.push('spirit');" in ta
for pid, label, pattern in purposes:
    db.execute("INSERT INTO purpose VALUES(?,?,?)", (pid, label, pattern))
    rx = re.compile(pattern, re.I)
    for i in items:
        if rx.search(i["tags"]):
            db.execute("INSERT INTO item_purpose VALUES(?,?)", (i["id"], pid))
assert not db.execute("PRAGMA foreign_key_check").fetchall(), "foreign key violations"
db.execute("INSERT INTO search(search) VALUES('optimize')")
db.commit(); db.execute("VACUUM"); db.close()
c = sqlite3.connect(out)
print(json.dumps({t: c.execute(f"SELECT count(*) FROM {t}").fetchone()[0] for t in ("hero", "ability", "item", "build_stage", "threat_answer", "hero_threat", "item_purpose", "claim", "search")} | {"bytes": out.stat().st_size}))
