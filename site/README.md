# Lab site (v0)

A standalone companion built from the same game knowledge with tools that neither the production companion nor the testing fork uses. Owner direction, 2026-12-16: the lab stands on its own and explores new and unfamiliar tools. It does not change `deadlock` or `deadlock_testing`.

| Layer | Tool | What it replaces in the companion |
|---|---|---|
| Knowledge | One **SQLite** file (381 KB) compiled by [data/build_db.py](data/build_db.py) from the companion's pinned data. Tables for heroes, abilities, items, builds, threats and purposes, plus a `claim` table giving each piece of guidance its kind and source | JSON arrays inlined into one HTML page |
| Querying | **SQLite's WebAssembly build** in the browser; **FTS5** full-text index with porter stemming, prefix indexes and BM25 ranking | Hand-written substring matching |
| Interface | **Svelte 5** (runes) compiled by **Vite** | Hand-written DOM code |
| Offline | **Installable web app** (service worker precache, about 1.6 MB) | An 86 MB single HTML file |

What it does:
- **Search** (Ctrl+K or /): an exact name first, then "For this need — suggestions", then ranked matches. It suggests names one edit away when nothing matches.
- **Enemy team card**: pick the enemies once, then read one line ("Buy Bullet Resilience").
- **Hero and item pages**: each piece of text is labelled with its kind ("Guide opinion" or "Game effect · summary, not verified").
- **Item pages** list which heroes' builds use the item, a reverse lookup the companion doesn't show.

Not yet built: art, sounds, the draft helper, compare, playtest tracker, learn guide and glossary.

## Build and check

```sh
npm ci
INCUMBENT=../../deadlock npm run data   # writes public/knowledge.sqlite from the pinned companion checkout
npm test                                # search unit tests and threat-rule parity with the companion
npx vite build                          # dist/
python tests/browser_smoke.py dist      # real browser: search, team card, pages, 390 px, offline reload
python tests/heldout_eval.py dist public/knowledge.sqlite ../experiments/search-heldout/queries.json
```

In-browser semantic search (Transformers.js) was considered and is blocked here, because huggingface.co is not on this session's allowed hosts.
