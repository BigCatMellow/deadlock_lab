"""Check a companion build that includes the best-match change against the lab's C2 prediction.

Usage: python transfer_check.py <companion_checkout> <queries.json> <lab_scores.json>
Drives the real Ctrl+K search over file:// (network blocked), maps every visible row to group:id
(including "Best match" and "Did you mean" rows), and reports found/top1/negative false positives
next to the lab's C2 numbers for the same set.
"""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
root, qpath, spath = (Path(a).resolve() for a in sys.argv[1:4])
H = json.loads((root / "src/data/heroes.json").read_text()); I = json.loads((root / "src/data/items.json").read_text())
def row_id(name, reason):
    h = next((h for h in H if h["name"] == name and reason == h["weaponClass"]), None)
    if h: return "hero:" + h["id"]
    i = next((i for i in I if i["name"] == name), None)
    if i and reason == i["effect"]: return "item:" + i["id"]
    for h in H:
        for a in h["abilities"]:
            if a["name"] == name and reason == h["name"] + " — " + a["effect"]: return "ability:" + h["id"] + "/" + a["id"]
    if h := next((h for h in H if h["name"] == name), None): return "hero:" + h["id"]
    return None
JS = """() => [...document.querySelectorAll('#globalResults .ux-search-group')].map(s => ({heading: s.querySelector('h3').textContent,
  rows: [...s.querySelectorAll('.ux-search-result')].map(b => ({name: b.querySelector('strong')?.textContent || '', reason: b.querySelector('small')?.textContent || ''}))}))"""
queries = json.loads(qpath.read_text()); tot = {"found": 0, "top1": 0, "scored": 0, "negFP": 0, "neg": 0}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
    ctx.add_init_script("window.CompanionSplash={settingsRow(){},stub:true}"); ctx.route("http**://**/*", lambda r: r.abort())
    pg = ctx.new_page(); errors = []; pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto((root / "dist/Deadlock_Companion.html").as_uri() + "#home"); pg.wait_for_function("Boolean(window.CompanionUX)"); pg.click("#globalButton")
    for q in queries:
        pg.fill("#globalSearch", q["q"]); pg.evaluate("CompanionUX.search()")
        rows = []
        for g in pg.evaluate(JS):
            label = g["heading"].split(" · ")[0]
            for r in g["rows"]: rows.append(None if label in ("Guide", "Glossary") else row_id(r["name"], r["reason"]))
        tg = {t["group"] + ":" + t["id"] for t in q["targets"]}; ac = {t["group"] + ":" + t["id"] for t in q["acceptable"]}
        if q["category"] in ("negative", "intent-unsupported"):
            tot["neg"] += 1; tot["negFP"] += any(r and r not in ac for r in rows)
        else:
            tot["scored"] += 1; pos = next((n for n, r in enumerate(rows, 1) if r in tg), 0); tot["found"] += pos > 0; tot["top1"] += pos == 1
    b.close()
lab = json.loads(spath.read_text())["summary"]["C2_best_match_plus_typo"]["total"]
print(json.dumps({"build": tot, "page_errors": errors, "lab_C2": {"found": lab["found"], "top1": lab["pos1"], "scored": lab["scored"], "negFP": lab["negFalse"], "neg": lab["negN"]}}))
