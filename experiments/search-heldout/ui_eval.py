"""Drive the incumbent's real global search (built offline file) and record visible results.

Usage: python ui_eval.py <incumbent_checkout> <queries.json> <out.json>
Read-only: loads dist/Deadlock_Companion.html via file://, blocks network, never edits the checkout.
queries.json: [{"q": str, ...}]. Output: per query, ordered visible rows [{group,name,reason}] and per-group totals.
"""
import json, sys, time, hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright

root, qpath, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
html = root / "dist" / "Deadlock_Companion.html"
queries = json.loads(qpath.read_text())
GROUP = {"Heroes": "hero", "Items": "item", "Abilities": "ability", "Guide": "guide", "Glossary": "glossary"}
JS = """() => [...document.querySelectorAll('#globalResults .ux-search-group')].map(s => ({
  heading: s.querySelector('h3').textContent,
  rows: [...s.querySelectorAll('.ux-search-result')].map(b => ({name: b.querySelector('strong')?.textContent || '', reason: b.querySelector('small')?.textContent || ''}))}))"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
    ctx.add_init_script("window.CompanionSplash={settingsRow(){},stub:true}")
    ctx.route("http**://**/*", lambda r: r.abort())
    page = ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(html.as_uri() + "#home")
    page.wait_for_function("Boolean(window.CompanionUX)")
    page.click("#globalButton")
    rows = []
    for item in queries:
        q = item["q"]
        page.fill("#globalSearch", q)
        page.evaluate("CompanionUX.search()")
        groups = page.evaluate(JS)
        visible, totals = [], {}
        for g in groups:
            label, n = g["heading"].split(" · ")
            totals[GROUP[label]] = int(n)
            visible += [{"group": GROUP[label], **r} for r in g["rows"]]
        rows.append({"q": q, "visible": visible, "totals": totals})
    version = b.version
    b.close()
out.write_text(json.dumps({"incumbent_file_sha256": hashlib.sha256(html.read_bytes()).hexdigest(), "chrome": version, "page_errors": errors, "rows": rows}, indent=1))
print(f"{len(rows)} queries, {len(errors)} page errors, chrome {version}")
