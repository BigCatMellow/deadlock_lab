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

Eight deterministic search cases exercised by operator during authoring; browser execution and the checked-in Node runner still need independent reproduction. No real user timings, baseline benchmark or comparative winner. Next: run the exact committed Node runner and both browser modes, correct defects, then collect paired trials; use an independent reviewer for the result. See parent roadmap for continuation. The initial experiment is deliberately framework-free, not a production architecture choice.
