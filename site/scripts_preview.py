"""Make a copy of dist/ for hosts that won't serve .sqlite or service workers (e.g. the claude.ai artifact preview):
the database as base64 text (knowledge.sqlite.b64.txt, read by App.svelte's fallback), no service worker.
Usage: python scripts_preview.py dist <out_dir>"""
import base64, re, shutil, sys
from pathlib import Path
src, out = Path(sys.argv[1]), Path(sys.argv[2])
shutil.rmtree(out, ignore_errors=True); shutil.copytree(src, out)
(out / "knowledge.sqlite.b64.txt").write_text(base64.b64encode((out / "knowledge.sqlite").read_bytes()).decode())
for f in ["knowledge.sqlite", "sw.js", "registerSW.js", *[p.name for p in out.glob("workbox-*.js")]]: (out / f).unlink(missing_ok=True)
html = out / "index.html"; html.write_text(re.sub(r'<script id="vite-plugin-pwa:register-sw"[^>]*></script>', "", html.read_text()))
print(sorted(str(p.relative_to(out)) for p in out.rglob("*") if p.is_file()))
