"""Score the lab site's real search UI on the lab's frozen held-out query sets, with the same metrics as
experiments/search-heldout (found, top1, negative false positives, intent found, wrong-only intent answers).

Usage: python tests/heldout_eval.py <dist_dir> <knowledge.sqlite> <queries.json>...
"""
import sys, json, socket, subprocess, time, sqlite3
from pathlib import Path
from playwright.sync_api import sync_playwright
dist, dbp, sets = Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3:]
c = sqlite3.connect(dbp)
names = {}
for kind, ref, name, extra in c.execute("SELECT 'hero', id, name, '' FROM hero UNION ALL SELECT 'item', id, name, '' FROM item UNION ALL SELECT 'ability', a.id, a.name, h.name FROM ability a JOIN hero h ON h.id = a.hero_id"):
    names[(kind, name, extra)] = f"{kind}:{ref}"
def rid(kind, name, detail):
    return names.get((kind, name, detail.split(" — ")[0] if kind == "ability" else ""))
s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
srv = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1", "--directory", str(dist)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
base = f"http://127.0.0.1:{port}/"; report = {}
try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome"); ctx = b.new_context(viewport={"width": 1280, "height": 860})
        ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith((base, "data:", "blob:")) else r.abort())
        pg = ctx.new_page(); pg.goto(base); pg.wait_for_selector("input[type=search]"); box = pg.locator("input[type=search]"); box.focus()
        for qs in sets:
            T = {"found": 0, "top1": 0, "scored": 0, "negFP": 0, "neg": 0, "intent_found": 0, "intent_n": 0, "intent_wrong_only": 0, "exact_top1": 0, "exact_n": 0}
            for q in json.loads(Path(qs).read_text()):
                box.fill(q["q"]); pg.wait_for_timeout(30)
                shown = pg.evaluate("[...document.querySelectorAll('#search-results [role=option]')].map(a=>[a.querySelector('small b').textContent,a.querySelector('strong').textContent,a.querySelector('small').textContent.replace(/^\\S+ /,'')])")
                rows = [rid(k, n, d) for k, n, d in shown]
                tg = {t["group"] + ":" + t["id"] for t in q["targets"]}; ac = {t["group"] + ":" + t["id"] for t in q["acceptable"]}
                if q["category"] in ("negative", "intent-unsupported"):
                    T["neg"] += 1; T["negFP"] += any(r and r not in ac for r in rows)
                else:
                    T["scored"] += 1; pos = next((i for i, r in enumerate(rows, 1) if r in tg), 0); T["found"] += pos > 0; T["top1"] += pos == 1
                    if q["category"] == "exact": T["exact_n"] += 1; T["exact_top1"] += pos == 1
                    if q["category"] == "intent":
                        T["intent_n"] += 1; T["intent_found"] += pos > 0
                        T["intent_wrong_only"] += bool(rows) and not any(r in tg or r in ac for r in rows)
            report[qs] = T
        b.close()
finally:
    srv.terminate()
print(json.dumps(report, indent=1))
