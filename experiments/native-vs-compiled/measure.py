"""Collect measurements for README/measure.json. Every number is produced by a command run here;
each command, its exit code, wall time and (trimmed) output are stored in measure.json["transcripts"].
Usage: python measure.py   (needs network to the npm registry for the cold-cache install step)
"""
from pathlib import Path
import gzip, hashlib, json, os, re, shutil, statistics, subprocess, time

HERE = Path(__file__).resolve().parent
SV = HERE / 'svelte'
REPO = HERE.parent.parent
PRE_EDIT_COMMIT = os.environ.get('PRE_EDIT_COMMIT', '2f51b58')
T = []


def run(cmd, cwd=SV, env=None, check=True, keep=4000):
    t0 = time.perf_counter()
    p = subprocess.run(cmd, cwd=cwd, shell=True, capture_output=True, text=True, env={**os.environ, **(env or {})})
    dt = time.perf_counter() - t0
    out = (p.stdout + p.stderr)
    T.append({'cmd': cmd, 'cwd': str(cwd), 'exit': p.returncode, 'wall_s': round(dt, 3), 'output': out[-keep:]})
    if check and p.returncode:
        raise SystemExit(f'command failed: {cmd}\n{out[-2000:]}')
    return p.returncode, out, dt


def sizes(data: bytes):
    return {'raw_bytes': len(data), 'gzip9_bytes': len(gzip.compress(data, 9, mtime=0)), 'sha256': hashlib.sha256(data).hexdigest()}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


m = {'note': 'All numbers from commands executed by measure.py on one machine; single-operator AI run, not human measurements.'}
_, out, _ = run("/usr/bin/google-chrome --version", cwd=HERE)
m['chrome'] = out.strip()
_, out, _ = run("node --version && npm --version", cwd=HERE)
m['node'], m['npm'] = out.split()
m['pinned_devDependencies'] = json.loads((SV / 'package.json').read_text())['devDependencies']

# ---- install: cold cache (empty npm cache dir, registry needed) and warm cache, from clean node_modules ----
inst = {}
cold = Path('/tmp/nvc_empty_npm_cache'); shutil.rmtree(cold, ignore_errors=True)
shutil.rmtree(SV / 'node_modules', ignore_errors=True)
_, _, dt = run(f"npm ci --no-audit --no-fund --cache {cold}")
inst['npm_ci_cold_cache_s'] = round(dt, 2)
warm = []
for _ in range(3):
    shutil.rmtree(SV / 'node_modules', ignore_errors=True)
    _, _, dt = run("npm ci --no-audit --no-fund")
    warm.append(round(dt, 2))
inst['npm_ci_warm_cache_s_runs'] = warm
inst['npm_ci_warm_cache_s_median'] = statistics.median(warm)
m['install'] = inst

_, out, _ = run("npm ls --all --parseable | wc -l")
_, out2, _ = run("npm ls --all --parseable | tail -n +2 | wc -l")
_, du, _ = run("du -sb node_modules | cut -f1")
_, cnt, _ = run("find node_modules -type f | wc -l")
m['dependencies'] = {'npm_ls_all_parseable_wc_l': int(out.strip()),
                     'packages_excluding_root': int(out2.strip()),
                     'node_modules_bytes': int(du.strip()), 'node_modules_files': int(cnt.strip()),
                     'direct_devDependencies': len(m['pinned_devDependencies'])}

# ---- build: 3 timed runs from clean dist (median) + determinism ----
builds, hashes = [], []
for _ in range(3):
    shutil.rmtree(SV / 'dist', ignore_errors=True)
    shutil.rmtree(SV / 'node_modules' / '.vite', ignore_errors=True)
    _, _, dt = run("npx vite build")
    builds.append(round(dt, 3)); hashes.append(sha(SV / 'dist' / 'index.html'))
# determinism from fully clean state (fresh npm ci + build), twice
clean_hashes = []
for _ in range(2):
    shutil.rmtree(SV / 'dist', ignore_errors=True); shutil.rmtree(SV / 'node_modules', ignore_errors=True)
    run("npm ci --no-audit --no-fund")
    run("npx vite build")
    clean_hashes.append(sha(SV / 'dist' / 'index.html'))
_, vbuild, _ = run("node node_modules/vite/bin/vite.js build 2>&1 | grep -E 'built in|dist/'")
m['build'] = {'cmd': 'npx vite build (wall clock incl. npx/node startup)', 'wall_s_runs': builds,
              'wall_s_median': statistics.median(builds), 'vite_reported': vbuild.strip(),
              'dist_sha256_timed_runs': hashes,
              'dist_sha256_clean_install_builds': clean_hashes,
              'deterministic': len(set(hashes + clean_hashes)) == 1}
_, gs, _ = run("git status --porcelain -- experiments/native-vs-compiled/svelte/dist", cwd=REPO)
m['build']['committed_dist_matches_rebuild'] = gs.strip() == ''

# ---- output bytes (pre-edit from git, post-edit from working tree) ----
files = {'baseline': 'experiments/native-vs-compiled/baseline/index.html',
         'native': 'experiments/native-vs-compiled/native/index.html',
         'svelte': 'experiments/native-vs-compiled/svelte/dist/index.html'}
out_sizes = {}
for v, f in files.items():
    pre = subprocess.run(['git', 'show', f'{PRE_EDIT_COMMIT}:{f}'], cwd=REPO, capture_output=True).stdout
    T.append({'cmd': f'git show {PRE_EDIT_COMMIT}:{f} | (python sizes)', 'exit': 0, 'output': json.dumps(sizes(pre))})
    out_sizes[v] = {'pre_edit': sizes(pre), 'post_edit': sizes((REPO / f).read_bytes())}
dist = (SV / 'dist' / 'index.html').read_text()
js = ''.join(re.findall(r'<script type="module"[^>]*>(.*?)</script>', dist, re.S))
out_sizes['svelte']['post_edit_inlined_js'] = sizes(js.encode())
m['output'] = out_sizes
_, gz, _ = run("for f in baseline/index.html native/index.html svelte/dist/index.html; do printf '%s raw=%s gzip9=%s\\n' $f $(wc -c <$f) $(gzip -9 -n -c $f | wc -c); done", cwd=HERE)
m['output']['shell_crosscheck'] = gz.strip()

# ---- source LOC / bytes (post-edit) ----
_, loc, _ = run("wc -l -c baseline/index.html native/index.html svelte/index.html svelte/vite.config.js svelte/src/* svelte/package.json", cwd=HERE)
m['source_wc_lines_bytes'] = loc.strip()

# ---- lookup() identical across variants ----
def fn(s):
    return re.search(r'function lookup\(records,query\)\{.*?\.map\(x=>x\.r\)\}', s).group(0)
lk = {v: hashlib.sha256(fn(Path(p).read_text()).encode()).hexdigest()[:16] for v, p in
      (('baseline', HERE / 'baseline/index.html'), ('native', HERE / 'native/index.html'), ('svelte_src', SV / 'src/lookup.js'))}
m['lookup_function_sha256_16'] = lk

# ---- known failure cases, executed ----
fail = {}
shutil.rmtree(SV / 'node_modules', ignore_errors=True)
code, out, _ = run(f"npm ci --no-audit --no-fund --offline --cache /tmp/nvc_empty_npm_cache_2", check=False, keep=800)
fail['registry_unavailable_empty_cache'] = {'cmd': 'npm ci --offline --cache <empty dir>', 'exit': code,
                                            'error': next((l for l in out.splitlines() if 'ERR' in l and 'code' in l), out.strip()[-200:])}
code, out, _ = run("npm ci --no-audit --no-fund --offline", check=False, keep=800)
fail['registry_unavailable_warm_cache'] = {'cmd': 'npm ci --offline (cache populated by earlier installs)', 'exit': code}
m['failure_cases'] = fail
run("npx vite build")  # leave a built dist + node_modules
(HERE / 'measure.json').write_text(json.dumps({**m, 'transcripts': T}, indent=1))
print(json.dumps(m, indent=1))
