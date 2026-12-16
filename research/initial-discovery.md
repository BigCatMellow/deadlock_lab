# Initial capability discovery — 2026-12-15

## Question and baseline

Which technology or interaction approach improves finding a relevant answer while minimizing attention diverted from the game, without losing the user's ability to use the companion offline?

VERIFIED by GitHub file retrieval: [existing README](https://github.com/BigCatMellow/deadlock/blob/main/README.md) blob 06b572bfc141f411d1e51f50097dd3e3dd8f63f3 describes a central HTML app, CSS/JS feature modules, JSON, Python build, separate hosted and offline outputs and Playwright. [Contract](https://github.com/BigCatMellow/deadlock/blob/main/AGENTS.md) blob 0928dd8de9802dd2c05365a9f664968ea8f1425e sets glanceability, no unrelated network traffic, rights, accessibility and separate push authorization. [Hero JSON](https://github.com/BigCatMellow/deadlock/blob/main/src/data/heroes.json) blob 59350f1fa400a6db2f7999ee7b716fa05f372b1e and [item JSON](https://github.com/BigCatMellow/deadlock/blob/main/src/data/items.json) blob e5801ea5e0dfd9f823e473765754a9f7d19bec20 inspected first records: IDs, names, categories and editorial summaries. [MOBA research](https://github.com/BigCatMellow/deadlock/tree/main/docs/moba-research) distinguishes observed outcomes from inferred causes. These are reference sources, not imported code or a live game-data guarantee.

UNKNOWN: incumbent measured lookup times, build overhead, browser failures, current actual asset bytes, user demand for native installation, saved-data interoperability, which framework helps. Pin incumbent commit and reproduce before comparative claims. The owner reports familiarity with existing tools as a blind spot, not an observed runtime defect.

## Candidate screening

Primary documentation checked 2026-12-15; recheck before adopting or pinning versions.

| Candidate | Verified capability / primary source | Fit hypothesis and discriminating evidence |
| --- | --- | --- |
| Keep incumbent | Existing README, above | No migration cost. Measure current lookup, patch edit/build, file and hosted behavior. |
| Native HTML/JS and custom elements | [MDN custom elements](https://developer.mozilla.org/en-US/docs/Web/API/Web_components/Using_custom_elements) | Reusable UI without requiring compiler. Compare same tasks and maintenance edits; beware shared state and manual wiring. |
| Svelte + Vite | [Svelte overview](https://svelte.dev/docs/svelte/overview), [Vite production build](https://vite.dev/guide/build) | Component and static build tooling. Verify build reproducibility, offline single-file packaging, dependency burden; no automatic file:// guarantee. |
| Installable offline web app | [MDN installability](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Guides/Making_PWAs_installable), [offline operation](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Guides/Offline_and_background_operation) | Hosted install and caching may help repeat access; HTTPS/localhost, browser support and cache-update behavior differ from direct-file offline. Test separately; no hosting or deployment in this arc. |
| Visual regression | [Playwright visual comparisons](https://playwright.dev/docs/test-snapshots) | Protect intended UI changes; compare pinned browser/device/font settings; snapshot agreement does not establish good UX. |
| Native desktop wrapper | Unverified candidate; defer primary-source research until a concrete desktop job is unmet | Installation, updates, permissions and platform support may outweigh value. No process attachment or game automation. |

## Cross-domain hypotheses

- IDE command palette: direct retrieval across categories vs hierarchical browse. Test identical tasks with the same data; compare time and correctness. Start here because no build system is needed.
- Cockpit/instrument design: distinguish urgent facts from explanation; measure glance duration and errors, not information density alone.
- Chess/sports analysis: compare alternative decisions under information available at the time, rather than infer quality from outcome. Use existing MOBA evidence and make uncertainty explicit; no automatic live advice or assumed game API.
- Retrieval practice: measure delayed recall against ordinary reading, with equal study time; do not claim learning benefit from a demo alone.
- Knowledge relationships: task-directed connections between threats, responses, abilities and items; compare retrieval relevance and source traceability against flat search.

These are hypotheses, not research-proven game outcomes. No external artwork or real player data is needed for initial tests. The first experiment is a reversible, dependency-free interaction probe, not a framework choice. Use [its protocol](../experiments/lookup/README.md) and compare the incumbent before claiming superiority.
