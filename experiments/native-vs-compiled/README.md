# Experiment 04 — Native custom elements vs compiled Svelte

Question: with behavior, fixture and CSS constant, what does Svelte 5 + Vite cost or buy versus native custom elements?

## Method

- `baseline/`: copy of `experiments/lookup/index.html`. `native/`: light-DOM `<lookup-results>` and `<trial-timer>` (light DOM keeps CSS and ids unchanged). `svelte/`: Svelte 5.61.1 + Vite 8.4.4, exact pins, one `dist/index.html` via vite-plugin-singlefile 2.3.4 (default multi-file output fails under file://, below).
- `smoke_all.py`: original `smoke.py` assertions via `page.goto(file://)`, offline, plus console errors, non-file page requests, keyboard path, 390px overflow, screenshot equality with baseline. Chrome 158.0.8127.107.
- Standard edit (patch-dependent badge + filter) applied to baseline, native, svelte in that order; `--edit` assertions. `measure.py` wrote `measure.json` with command transcripts.

## Results (post-edit)

| | baseline | native | svelte |
|---|---|---|---|
| Output raw bytes (pre-edit) | 7041 (6348) | 8321 (7642) | 47934 (45362) |
| Output gzip -9 | 2739 | 3246 | 18919 |
| Source lines / bytes | 27 / 7041 | 49 / 8321 | 128 / 8284, 8 files |
| Edit files, chars +/- | 1, 698/5 | 1, 684/5 | 4, 597/0 |
| Edit rebuild | no | no | yes |
| Edit to passing smoke | 51.9 s* | 6.2 s | 7.3 s |
| Smoke + pixels | pass | pass | pass |

Svelte: build median 0.733 s (3 runs); dist sha256 identical over 5 builds, 2 from fresh `npm ci`; 40 packages (`npm ls` 41 lines with root); node_modules 81,097,911 bytes; `npm ci` 2.1 s cold cache, 1.33 s warm median.

*Not comparable: baseline went first and includes two test corrections, while native and svelte used edit scripts prepared in advance. All edit times are single-operator AI wall clock, not human effort.

## Failure cases (executed)

- No registry, empty npm cache: `npm ci --offline` fails (ENOTCACHED); warm cache works. Baseline/native need no install.
- Default Vite multi-file build (`--base /` or `./`) via file://: module script blocked by CORS (origin null); app never mounts.

## Interpretation

No human or UX timing was collected. Pixels match across variants, so interface quality is not attributable to framework. Here Svelte cost ~6x output bytes, an 81 MB toolchain with registry dependency, a rebuild step and a 4-file edit; it bought declarative templates but no measured behavior difference on six records. Evidence suggests native custom elements suffice at this scale; one operator, one edit, one browser — uncertain beyond that.

## Operator reconciliation (2026-12-16)

A bounded worker ran this experiment in an isolated directory. The operator then re-ran `python smoke_all.py --edit` (all pass, pixels identical) and rebuilt with `npx vite build`; the dist sha256 `31f996a5…a821` matched the committed file. `node_modules` is not committed: run `npm ci` in `svelte/`. Logs keep the original absolute paths from that run. `measure.json` reports the browser as "Chrome for Testing". The same build (158.0.8127.107) ran at /usr/bin/google-chrome.
