# Lab site (v0)

A standalone companion built from the same game knowledge with tools that neither the production companion nor the testing fork uses. Owner direction, 2026-12-16: the lab stands on its own and explores new and unfamiliar tools. It does not change `deadlock` or `deadlock_testing`.

| Layer | Tool | What it replaces in the companion |
|---|---|---|
| Knowledge | One **SQLite** file (about 385 KB) compiled by [data/build_db.py](data/build_db.py) from the companion's pinned data. Tables for heroes, abilities, items, builds, threats and purposes, plus a `claim` table giving each piece of guidance its kind and source | JSON arrays inlined into one HTML page |
| Querying | **SQLite's WebAssembly build** in the browser; **FTS5** full-text index with porter stemming, prefix indexes and BM25 ranking | Hand-written substring matching |
| Interface | **Svelte 5** (runes) compiled by **Vite** | Hand-written DOM code |
| Offline | **Installable web app** (service worker precache, about 1.8 MB including the bundled font) | An 86 MB single HTML file |
| Correctness | **TypeScript** (strict, checked by svelte-check). Row types are generated from the database schema, and every SQL statement lives in one typed module ([queries.ts](src/lib/queries.ts)) that a test runs against the real database | Plain JavaScript |
| Data | **pydantic** contracts on the source JSON, plus SQLite foreign keys and CHECK constraints. [diff_db.py](data/diff_db.py) lists every changed fact between two data builds for review | Data read as-is |
| Look | **Playwright screenshot comparison** of 4 views at desktop and phone width (`npm run visual`). Baselines are Linux + Chrome renders with the bundled Inter font | Manual review |

What it does:
- **Search** (Ctrl+K or /): an exact name first, then "For this need — suggestions", then ranked matches. It suggests names one edit away when nothing matches.
- **Enemy team card**: pick the enemies once, then read one line ("Buy Bullet Resilience").
- **Hero and item pages**: each piece of text is labelled with its kind ("Guide opinion" or "Game effect · summary, not verified").
- **Item pages** list which heroes' builds use the item, a reverse lookup the companion doesn't show.

Not yet built: art, sounds, the draft helper, compare, playtest tracker, learn guide and glossary. The size comparison below is therefore not like for like: most of the companion's 86 MB is art and sounds.

## Results so far

Fresh, pre-registered set 4 ([details](../experiments/search-heldout/heldout-4/README.md)): the lab site found 14 of 40, against 10 for the testing fork. Both got 10/10 exact names first. The lab site showed 0 false positives against the fork's 1. Need queries: 4/30 (lab site) vs 0/30 (fork); wrong-only answers 1 vs 2. The whole offline app is about 1.8 MB, against the companion's 86 MB offline file (not like for like: no art or sound yet). It is ready in about 0.4–0.5 s locally.

## Do the checks earn their place?

In a pre-registered experiment ([09](../experiments/defect-catch/README.md)), an independent agent planted 20 realistic bugs. The old checks caught 5. The new ones caught 10 of the 15 the old checks missed (67%): screenshots 8, TypeScript 5, data contracts 3, query test 2. Two of the remaining misses led to new guards (a link check and a no-duplicate-build rule). Of the other three, one needs a behaviour test (the enemy picker), and two are wrong-but-valid data values that only a person reviewing [diff_db.py](data/diff_db.py)'s change list would catch.

## Build and check

```sh
npm ci
INCUMBENT=../../deadlock npm run data   # writes public/knowledge.sqlite from the pinned companion checkout
INCUMBENT=../../deadlock npm test       # search, query and threat-rule tests
npm run check                           # TypeScript (svelte-check)
python tests/data_contracts_test.py ../../deadlock   # contracts accept real data, reject 12 kinds of bad data
npm run visual                          # screenshot comparison (npm run visual:update to accept a change)
npx vite build                          # dist/
python tests/browser_smoke.py dist      # real browser: search, team card, pages, 390 px, offline reload
python tests/heldout_eval.py dist public/knowledge.sqlite ../experiments/search-heldout/queries.json
python scripts_preview.py dist preview   # copy for hosts that refuse .sqlite and service workers
```

`npm audit` reports 4 moderate advisories, all in build-time tooling (workbox-build and minimatch, via vite-plugin-pwa), none in the shipped app.

In-browser semantic search (Transformers.js) was considered and is blocked here, because huggingface.co is not on this session's allowed hosts.
