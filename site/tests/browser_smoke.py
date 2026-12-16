"""Browser smoke test for the lab site build (dist/), served from 127.0.0.1; all other network blocked.

Usage: python tests/browser_smoke.py [dist_dir] [screenshot_dir]
Checks: loads with no page/console errors; search (exact item first, need suggestions, typo suggestion,
keyboard Enter); enemy-team card; hero and item pages; 390 px has no horizontal overflow;
after the service worker installs, a reload with the network offline still works.
"""
import sys, subprocess, socket, time, json
from pathlib import Path
from playwright.sync_api import sync_playwright
dist = Path(sys.argv[1] if len(sys.argv) > 1 else "dist").resolve(); shots = Path(sys.argv[2]) if len(sys.argv) > 2 else None
s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
srv = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1", "--directory", str(dist)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1); base = f"http://127.0.0.1:{port}/"
out = {}
try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for w, h in ((1280, 860), (390, 844)):
            ctx = b.new_context(viewport={"width": w, "height": h})
            ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith((base, "data:", "blob:")) else r.abort())
            pg = ctx.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: m.type == "error" and errs.append(m.text))
            t0 = time.perf_counter(); pg.goto(base); pg.wait_for_selector("text=Against this team"); ready = time.perf_counter() - t0
            box = pg.locator("input[type=search]")
            def rows(q):
                box.fill(q); pg.wait_for_timeout(50)
                return pg.evaluate("[...document.querySelectorAll('#search-results .group')].map(g=>[g.querySelector('h3').textContent,[...g.querySelectorAll('strong')].map(s=>s.textContent)])")
            r = rows("healbane"); assert r[0] == ["Best match", ["Healbane"]], r
            r = rows("stop their healing"); assert r[0][0].startswith("For this need") and "Healbane" in r[0][1], r
            r = rows("healbaine"); assert r[-1][0] == "Did you mean" and "Healbane" in r[-1][1], r
            box.fill("wraith"); box.press("Enter"); pg.wait_for_selector("h1:text('Wraith')"); assert "#/hero/wraith" in pg.url
            for start in ("#/hero/wraith", "#/item/extra-health"):  # every in-app link leads to a real hero or item page
                pg.goto(base + start); pg.wait_for_selector("h1")
                links = pg.eval_on_selector_all("main a[href^='#/']", "as => [...new Set(as.map(a => a.getAttribute('href')))]")
                assert links, start
                for href in links:
                    pg.goto(base + href); pg.wait_for_selector("h1", timeout=5000)
                    assert pg.locator("text=Against this team").count() == 0, f"{start}: link {href} fell back to the home page"
            pg.goto(base + "#/item/healbane"); pg.wait_for_selector("h1:text('Healbane')")
            assert pg.locator("text=In builds for").count() == 1
            pg.goto(base); pg.wait_for_selector("text=Against this team")
            pg.click("button.pick")
            for n in ("Seven", "Dynamo", "Mirage"): pg.locator(".picker button", has_text=n).first.click()
            pg.click("button.pick"); answer = pg.locator(".answer").inner_text()
            overflow = pg.evaluate("document.documentElement.scrollWidth > innerWidth")
            if shots:
                shots.mkdir(parents=True, exist_ok=True); pg.screenshot(path=str(shots / f"home-{w}.png"), full_page=False)
                rows("stop their healing"); pg.screenshot(path=str(shots / f"search-{w}.png"))
            pg.goto(base)
            pg.wait_for_function("navigator.serviceWorker.ready.then(()=>true)"); pg.reload(); pg.wait_for_function("!!navigator.serviceWorker.controller", timeout=15000)
            ctx.set_offline(True); pg.reload(); pg.wait_for_selector("text=Against this team", timeout=15000); offline_ok = True
            out[f"{w}px"] = {"ready_s": round(ready, 2), "errors": errs, "team_answer": answer.strip(), "overflow": overflow, "offline_reload": offline_ok}
            assert not errs and not overflow, out
            ctx.close()
        b.close()
finally:
    srv.terminate()
print(json.dumps(out, indent=1)); print("RESULT PASS")
