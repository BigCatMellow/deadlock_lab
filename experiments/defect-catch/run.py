"""Seeded-defect experiment: apply one planted bug at a time to a copy of the lab site and record which check catches it.

Usage: python run.py <site_dir> <incumbent_checkout> <mutations.json> <out.json> [--only ID ...]
Layers (each pass/fail is recorded independently; a layer that cannot run counts as "caught" only if the failure is the bug's doing):
  unit      node --test tests/search.test.ts tests/rules.test.ts      (existed before TypeScript; baseline)
  queries   node --test tests/queries.test.ts                         (new: runs every SQL query)
  types     svelte-check --fail-on-warnings                           (new: TypeScript)
  data      python data/build_db.py with LAB_ALLOW_UNPINNED=1         (new: pydantic contracts + foreign keys)
  pin       python data/build_db.py without it                        (new: provenance pin; any data change fails it)
  build     vite build                                                (always existed)
  smoke     tests/browser_smoke.py                                    (existed before; baseline)
  visual    playwright screenshot comparison                          (new)
Baseline = build + unit + smoke. A defect counts as caught by a layer if that layer fails on the mutant and passes on the clean copy.
"""
import json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
site, inc, muts, out = (Path(a).resolve() for a in sys.argv[1:5])
only = set(sys.argv[sys.argv.index("--only") + 1:]) if "--only" in sys.argv else None
mutations = json.loads(muts.read_text())
DATA_FILES = ["src/data/heroes.json", "src/data/items.json", "src/features/threat-answer.js", "src/features/usability.js"]

def run(cmd, cwd, env=None, timeout=300):
    try:
        r = subprocess.run(cmd, cwd=cwd, env={**os.environ, **(env or {})}, capture_output=True, text=True, timeout=timeout)
        return r.returncode == 0, (r.stdout + r.stderr)[-1500:]
    except subprocess.TimeoutExpired:
        return False, "timeout"

def workspace():
    tmp = Path(tempfile.mkdtemp(prefix="defect-"))
    shutil.copytree(site, tmp / "site", ignore=shutil.ignore_patterns("node_modules", "dist", "test-results", "playwright-report"))
    (tmp / "site" / "node_modules").symlink_to(site / "node_modules")
    for f in DATA_FILES:
        (tmp / "inc" / f).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(inc / f, tmp / "inc" / f)
    return tmp

def layers(tmp):
    s, i = tmp / "site", tmp / "inc"; env = {"INCUMBENT": str(i)}
    res = {}
    res["pin"] = run([sys.executable, "data/build_db.py", str(i), "public/knowledge.sqlite"], s)
    res["data"] = run([sys.executable, "data/build_db.py", str(i), "public/knowledge.sqlite"], s, {"LAB_ALLOW_UNPINNED": "1"})
    if not res["data"][0]:  # later layers need a database; keep the clean one so they test the code change alone
        shutil.copy2(site / "public" / "knowledge.sqlite", s / "public" / "knowledge.sqlite")
    res["unit"] = run(["node", "--test", "tests/search.test.ts", "tests/rules.test.ts"], s, env)
    res["queries"] = run(["node", "--test", "tests/queries.test.ts"], s, env)
    res["types"] = run(["npx", "svelte-check", "--tsconfig", "./tsconfig.json", "--fail-on-warnings"], s)
    res["build"] = run(["npx", "vite", "build"], s)
    if res["build"][0]:
        res["smoke"] = run([sys.executable, "tests/browser_smoke.py", "dist"], s)
        res["visual"] = run(["npx", "playwright", "test"], s)
    else:
        res["smoke"] = res["visual"] = (False, "no build")
    return res

def apply(tmp, m):
    root = tmp / ("inc" if m["file"].startswith("incumbent:") else "site")
    path = root / m["file"].removeprefix("incumbent:")
    text = path.read_text()
    if text.count(m["old"]) != 1: raise SystemExit(f"{m['id']}: 'old' must occur exactly once in {m['file']} (found {text.count(m['old'])})")
    path.write_text(text.replace(m["old"], m["new"]))

t0 = time.time(); clean = workspace(); base = {k: v[0] for k, v in layers(clean).items()}; shutil.rmtree(clean)
assert all(base.values()), f"clean copy must pass every layer: {base}"
rows = []
for m in mutations:
    if only and m["id"] not in only: continue
    tmp = workspace(); apply(tmp, m); res = layers(tmp); shutil.rmtree(tmp)
    caught = {k: (not ok) for k, (ok, _) in res.items()}
    rows.append({"id": m["id"], "category": m["category"], "description": m["description"], "caught": caught,
                 "baseline_caught": caught["build"] or caught["unit"] or caught["smoke"],
                 "new_caught": any(caught[k] for k in ("queries", "types", "data", "visual")),
                 "first_lines": {k: v[1][-300:] for k, v in res.items() if not v[0]}})
    print(m["id"], "".join(k[0].upper() if c else "." for k, c in caught.items()), flush=True)
summary = {"n": len(rows), "baseline_caught": sum(r["baseline_caught"] for r in rows), "any_caught": sum(any(r["caught"].values()) for r in rows),
           "missed_by_baseline_caught_by_new": sum((not r["baseline_caught"]) and r["new_caught"] for r in rows),
           "missed_by_all": [r["id"] for r in rows if not any(v for k, v in r["caught"].items() if k != "pin")],
           "per_layer": {k: sum(r["caught"][k] for r in rows) for k in base}, "seconds": round(time.time() - t0)}
out.write_text(json.dumps({"summary": summary, "rows": rows}, indent=1)); print(json.dumps(summary, indent=1))
