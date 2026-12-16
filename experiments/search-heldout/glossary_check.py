"""Check that no glossary term typed exactly into global search is overridden by a different Best match row.
Usage: python glossary_check.py <companion dist html>"""
import sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path(sys.argv[1]).resolve().as_uri()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome");ctx=b.new_context(viewport={"width":1440,"height":900},reduced_motion="reduce")
    ctx.add_init_script("window.CompanionSplash={settingsRow(){},stub:true}");ctx.route("http**://**/*",lambda r:r.abort())
    pg=ctx.new_page();pg.goto(html+"#home");pg.wait_for_function("Boolean(window.CompanionUX)&&Boolean(window.companionLearning)")
    terms=pg.evaluate("(window.companionLearning.terms?window.companionLearning.terms().map(t=>t.name):null)")
    if terms is None: terms=pg.evaluate("[...new Set('abcdefghijklmnopqrstuvwxyz'.split('').flatMap(c=>window.companionLearning.search(c).map(t=>t.name)))]")
    pg.click("#globalButton");bad=[]
    for t in terms:
        pg.fill("#globalSearch",t);pg.evaluate("CompanionUX.search()")
        h=pg.locator(".ux-search-group h3").first.text_content() if pg.locator(".ux-search-group h3").count() else ""
        if h.startswith("Best match"):
            bm=pg.locator(".ux-search-group").first.locator("strong").first.text_content()
            if bm.strip().lower()!=t.strip().lower(): bad.append([t,bm])
    print(json.dumps({"terms":len(terms),"overridden":bad}))
    b.close()
