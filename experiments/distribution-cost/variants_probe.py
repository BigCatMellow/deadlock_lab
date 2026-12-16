"""Split the incumbent offline file's cost into art, audio and the rest (read-only; variants built in a temp dir).

Usage: python variants_probe.py <incumbent_checkout> <runs> <out.json>
Variants: full (as shipped); no_art (art-embedded JSON emptied, as in src/index.html); no_art_no_audio (also every
inline data:audio URI emptied). Measures ready time, first search, JS heap and page errors as load_probe.py does.
"""
import json, re, sys, time, statistics, tempfile, hashlib, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
root, runs, out = Path(sys.argv[1]), int(sys.argv[2]), Path(sys.argv[3])
full = (root / "dist/Deadlock_Companion.html").read_text(encoding="utf-8")
m = re.search(r'(<script id="art-embedded" type="application/json">)(.*?)(</script>)', full, re.S)
no_art = full[:m.start()] + m.group(1) + "{}" + m.group(3) + full[m.end():]
no_audio = re.sub(r"data:audio/[^\"')\s]+", "data:audio/mpeg;base64,", no_art)
tmp = Path(tempfile.mkdtemp())
variants = {"full": full, "no_art": no_art, "no_art_no_audio": no_audio}
res = {"chars": {"total": len(full), "art_block": len(m.group(2)), "audio_data_uris": sum(len(x) for x in re.findall(r"data:audio/[^\"')\s]+", full))}, "variants": {}}
with sync_playwright() as p:
    for name, html in variants.items():
        f = tmp / f"{name}.html"; f.write_text(html, encoding="utf-8")
        samples = []
        for _ in range(runs):
            b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
            ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
            ctx.add_init_script("window.CompanionSplash={settingsRow(){},stub:true}")
            ctx.route("http**://**/*", lambda r: r.abort())
            page = ctx.new_page(); errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            t0 = time.perf_counter(); page.goto(f.as_uri() + "#home", wait_until="commit", timeout=180000)
            page.wait_for_function("Boolean(window.CompanionUX)", timeout=180000); ready = time.perf_counter() - t0
            page.click("#globalButton"); page.fill("#globalSearch", "Wraith"); page.evaluate("CompanionUX.search()")
            page.wait_for_selector("#globalResults .ux-search-result"); first = time.perf_counter() - t0
            heap = ctx.new_cdp_session(page).send("Runtime.getHeapUsage")["usedSize"] / 1e6
            samples.append({"ready_s": round(ready, 3), "first_search_s": round(first, 3), "js_heap_used_mb": round(heap, 1), "page_errors": errors})
            b.close()
        res["variants"][name] = {"bytes": f.stat().st_size, "sha256": hashlib.sha256(f.read_bytes()).hexdigest()[:16], "samples": samples,
                                 "median_ready_s": statistics.median(s["ready_s"] for s in samples),
                                 "median_heap_mb": statistics.median(s["js_heap_used_mb"] for s in samples)}
shutil.rmtree(tmp, ignore_errors=True)
out.write_text(json.dumps(res, indent=1))
print(json.dumps({k: {kk: v[kk] for kk in ("bytes", "median_ready_s", "median_heap_mb")} | {"errors": sum(len(s["page_errors"]) for s in v["samples"])} for k, v in res["variants"].items()}, indent=1))
