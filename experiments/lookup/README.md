# Experiment 01 — Browse versus universal lookup

Status: initial implementation; comparative trial NOT RUN. Accountable owner: current lab operator. Source of truth: [roadmap](../../ROADMAP.md), [discovery brief](../../research/initial-discovery.md), this protocol and exact prototype revision. Use synthetic fixture, not game advice. No dependency install, no asset copies, no network.

## Task contract

Goal: make two isolated lookup interaction modes executable on identical data and define a fair comparison. May change this directory only; no migration or release. Prerequisite: synthetic records and local browser. Acceptance: both modes return the correct record, keyboard and touch work, empty/no-match cases are clear, no external requests or console errors, direct-file open works. Owner verifies source/logic, independent reviewer verifies implementation and challenges methodology before recommendation. If tests fail, correct within directory. Missing browser blocks browser verification, not source research; no invented timings.

## Run

Open index.html directly in a browser. For logic tests run `node experiments/lookup/test.cjs` from repo root (Node needed only for tests). Search accepts multiple terms and punctuation; category browse uses the same records. Result choice ends trial and shows elapsed milliseconds plus action count. Action count is category clicks, input events (not necessarily keystrokes), mode changes and selection; treat separately from time. No persistent logging. No motion, accounts or external data.

## Frozen task set

| Prompt | Expected ID |
| --- | --- |
| Find a way to reduce enemy recovery | item-heal |
| Find the profile for fighting from a distance | hero-ranged |
| Find a way to reposition | item-move |
| Find the concept for controlling lane units | concept-wave |
| Find the concept about forcing a response | concept-pressure |
| Find a durable short-range profile | hero-example |

Record correct/incorrect, elapsed ms, actions and observed friction per attempt; record device, browser/version, viewport, input method and mode order. Start from cleared state for each task. Alternate mode order between participants; vary task order and report practice effects. Use at least two participants if available; otherwise explicitly label single-user exploratory evidence. Compare medians and error counts, not just fastest run. Keep same content and display conditions. Inspect narrow viewport, keyboard focus, offline direct-file, and no external requests. For incumbent comparison, pin its revision and adapt equivalent tasks to actual game data; report content differences rather than equating six synthetic records with production.

Reject a treatment if correctness or accessibility worsens; investigate if time benefit is inconclusive. Provisional trial threshold (not a user requirement): at least 20% lower median elapsed time with no additional errors; small sample cannot establish general effectiveness. A win is evidence for interaction design, not for a framework. Compare native vs compiled implementation only after interaction measurement; preserve same fixture and protocol.

## Evidence and next action

Operator verification 2026-12-15 (not independent review):

- Retrieved and reconstructed exact Git blobs: HTML `bf7c80ed8aa692311de2e3ec84d2a241b342d662`, Node runner `3a2750098b7fa3e3e9883f5832cadb5e4210407a`. Both matched local git hash-object.
- Node 22.16.0: `8/8 lookup tests passed`.
- Chromium 144.0.7559.96, Playwright Python, offline browser context with exact HTML injected via set_content: passed touch browse/search, trial counts, no-match/reset, 390px mobile no horizontal overflow, desktop keyboard search; zero mobile page errors/HTTP requests. Run `python experiments/lookup/smoke.py` with Playwright and its browser installed (optional CHROMIUM_PATH). Executed smoke blob `7beec40815743dd350c9bb63d3a104cef9ce1d1b`.
- Environment refused direct file navigation (ERR_BLOCKED_BY_ADMINISTRATOR); set_content proves interaction only, not file:// packaging. Git DNS unavailable; connector retrieval plus exact hash comparison recovered verification. No permission changes attempted.
- Corrected a test expression escaping defect before successful execution; a first smoke assertion used an ambiguous status-role locator (output also has that role); now uses explicit result status ID. Test failures were not counted as passes. A connector read also rejected an unsupported argument; corrected to use ref.

No actual participant trials, incumbent benchmark, cross-browser or direct-file verification, or independent review. A tiny fixture cannot demonstrate performance at production scale. Update 2026-12-16: `node test.cjs` passed 8/8 on Node 22.23.5, and smoke.py passed on system Chrome 158 (`CHROMIUM_PATH=/usr/bin/google-chrome`). Real file:// navigation is covered by [experiment 04](../native-vs-compiled/README.md). Next: pin incumbent and measure equivalent tasks, then collect counterbalanced paired trials. Treat action counts and timing separately; never treat automated input events as human effort. The experiment is framework-free by design, not a framework selection.
