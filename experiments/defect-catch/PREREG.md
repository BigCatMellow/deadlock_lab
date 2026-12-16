# Experiment 09 — Which checks catch the mistakes agents make? (pre-registered)

Question: TypeScript, a query test, data contracts (pydantic + SQLite foreign keys) and screenshot comparison were added to the lab site on 2026-12-16. How many realistic bugs do they catch that the earlier checks (build, unit tests, browser smoke) miss? This bears directly on a multi-agent workflow, where agents edit code nobody re-reads.

Method, fixed before any bug is written:
- **Bugs:** a separate agent writes 20 planted bugs. It sees the site's `src/`, `data/build_db.py` and the companion's data files, but not the tests, the data contracts, the screenshot setup or this runner. Each bug is one exact text replacement that causes observable wrong behaviour. The mix is 6 logic, 5 naming/shape (property, column, table, import or prop names), 3 markup or style, and 6 data errors in the companion's JSON.
- **Runner:** [run.py](run.py) applies each bug alone to a fresh copy and runs every layer. A layer catches a bug if it fails on the mutant; the clean copy must pass every layer first.
- **Baseline:** build + unit tests + browser smoke. **New:** query test, type check, data contracts, screenshots. The provenance pin catches any data change by design, so it is reported separately and excluded from "missed by all".

Hypothesis and decision rule, fixed now:
- If the new layers catch at least 30% of the bugs the baseline misses, they are kept as the lab's default checks.
- Any new layer that catches nothing, or that raised a false alarm on clean code (screenshots: 0 failures in 10 clean runs before this file), is reported as candidate for removal.
