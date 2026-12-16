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
- Next discriminating test (in a scratch copy, not the incumbent): an art-free offline variant to separate data and logic cost from art cost, measured on the owner's real hardware.

Heap counts the art embedded in the offline file as strings, but not the web build's decoded images, so the 13× ratio may overstate the true memory difference. Not measured: total process memory, phones, slow disks, cold OS cache, hosted CDN behavior.
