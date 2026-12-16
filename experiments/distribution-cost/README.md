# Experiment 05 — Incumbent distribution cost

Question: does the incumbent's single-file offline build cost enough to justify a different distribution? Read-only, revision `ae48aa488d6f88175b0580865e0a3bd2bbc330e5`, checked-in `dist/`.

Method: [load_probe.py](load_probe.py) starts a fresh system Chrome 158 per run (3 runs) on a 2-core cloud VM. It opens the offline file over `file://` and the web build from a local `127.0.0.1` server, with all other network blocked. Ready = `window.CompanionUX` exists. First search = a "Wraith" search returns a row. Heap = CDP `Runtime.getHeapUsage` after the search. The OS file cache is warm after run 1.

| Build | Bytes | Files | Median ready | Median first search | JS heap used |
|---|---:|---:|---:|---:|---:|
| Offline single file | 86,283,321 | 1 | 0.87 s | 2.02 s | 95.5 MB |
| Web build (local HTTP) | 65,063,195 total, fetched on demand | 1,042 | 0.28 s | 0.77 s | 7.2 MB |

Raw samples: [results.json](results.json). The incumbent's own boot comment still says "40 MB offline file", so that comment is stale.

Interpretation:

- **Not supported:** the idea that the 86 MB file is slow to open on desktop. It is ready in under 1 s here.
- **Supported, consequence unknown:** the offline file holds about 13× more JS heap than the web build, because it embeds art. Whether that matters next to a running game was not measured (no game process, no gaming PC, no phone).
- The cost decomposition is below. It still needs measuring on the owner's real hardware.

Heap counts the art embedded in the offline file as strings, but not the web build's decoded images, so the 13× ratio may overstate the true memory difference. Not measured: total process memory, phones, slow disks, cold OS cache, hosted CDN behavior.

## Decomposition ([variants_probe.py](variants_probe.py) → [variants.json](variants.json))

Variants were built in a temp directory from the shipped file. The incumbent is untouched and the variants are not committed. `no_art` empties the embedded art JSON, as `src/index.html` does. `no_art_no_audio` also empties every inline audio data URI, so it is a measurement probe, not a shippable build: sounds would be silent. Each variant ran 3 times with 0 page errors.

| Variant | Bytes | Median ready | Median JS heap |
|---|---:|---:|---:|
| Full (shipped) | 86,283,321 | 0.87 s | 95.5 MB |
| No art | 46,487,231 | 0.27 s | 51.6 MB |
| No art, no audio | 2,903,939 | 0.26 s | 8.5 MB |

Character shares of the shipped file: art block 39.8 M, inline audio 43.6 M, everything else about 2.9 M.

Finding: **art and audio share the cost about equally.** Audio is slightly more characters (43.6 M vs 39.8 M), and removing either frees about 43–44 MB of heap. Art accounts for almost all of the ready-time difference: about 0.60 s, against 0.01 s for audio. No audio-only variant was run. The remaining 2.9 M includes about 1.5 M of images outside the art block, so text, data and logic are about 1.4 M.

Possible transfer (owner decision, not done here): offer a lighter offline copy without voice and sound data, or with art as an option. The cost is losing sounds and art offline. The benefit next to a running game is still unmeasured.

## Decision (2026-12-16)

**Declined for now:** a lighter offline copy without art or audio. The owner delegated the call to the operator's lean. Load time is not a problem (under 1 s), and the memory benefit next to a running game is unmeasured. Revisit only if a real-hardware measurement with the game running shows memory pressure.
