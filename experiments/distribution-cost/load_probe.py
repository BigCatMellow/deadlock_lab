"""Measure time-to-usable and memory of the incumbent's offline file and web build (read-only).

Usage: python load_probe.py <incumbent_checkout> <runs> <out.json>
'Usable' = window.CompanionUX exists and global search returns a hero result. Fresh browser per run (cold-ish; OS file cache warm after run 1).
Web build is served from the checkout by a local http.server on 127.0.0.1 (no external network).
"""
import json, sys, time, subprocess, statistics, socket, os
from pathlib import Path
from playwright.sync_api import sync_playwright

root, runs, out = Path(sys.argv[1]), int(sys.argv[2]), Path(sys.argv[3])
def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p
port = free_port()
srv = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1", "--directory", str(root)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.5)
targets = {"offline_file": (root / "dist/Deadlock_Companion.html").as_uri(), "web_build_local_http": f"http://127.0.0.1:{port}/dist/web/index.html"}
res = {}
try:
    with sync_playwright() as p:
        for name, url in targets.items():
            samples = []
            for _ in range(runs):
                b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--enable-precise-memory-info"])
                ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
                ctx.add_init_script("window.CompanionSplash={settingsRow(){},stub:true}")
                ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith(("file:", "data:", "blob:", f"http://127.0.0.1:{port}")) else r.abort())
                page = ctx.new_page()
                bytes_in = []
                page.on("response", lambda r: bytes_in.append(r.url))
                t0 = time.perf_counter()
                page.goto(url + "#home", wait_until="commit", timeout=180000)
                page.wait_for_function("Boolean(window.CompanionUX)", timeout=180000)
                t_ready = time.perf_counter() - t0
                page.click("#globalButton"); page.fill("#globalSearch", "Wraith"); page.evaluate("CompanionUX.search()")
                page.wait_for_selector("#globalResults .ux-search-result")
                t_search = time.perf_counter() - t0
                cdp = ctx.new_cdp_session(page)
                heap = cdp.send("Runtime.getHeapUsage")
                dom = page.evaluate("document.documentElement.outerHTML.length")
                samples.append({"ready_s": round(t_ready, 3), "first_search_s": round(t_search, 3), "js_heap_used_mb": round(heap["usedSize"]/1e6, 1), "dom_chars": dom, "responses": len(bytes_in)})
                b.close()
            res[name] = {"url": url.replace(str(port), "PORT"), "samples": samples,
                         "median_ready_s": statistics.median(s["ready_s"] for s in samples),
                         "median_first_search_s": statistics.median(s["first_search_s"] for s in samples)}
finally:
    srv.terminate()
off = root / "dist/Deadlock_Companion.html"
web = root / "dist/web"
res["bytes"] = {"offline_file": off.stat().st_size, "web_build_total": sum(f.stat().st_size for f in web.rglob("*") if f.is_file()), "web_build_files": sum(1 for f in web.rglob("*") if f.is_file())}
res["chrome"] = "system google-chrome"
out.write_text(json.dumps(res, indent=1)); print(json.dumps({k: (v if k == "bytes" else {kk: v[kk] for kk in v if kk.startswith("median")}) for k, v in res.items() if k != "chrome"}, indent=1))
