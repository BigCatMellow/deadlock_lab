# Deadlock match evidence archive

Collected December 17, 2026 (UTC). Raw evidence owned by the capture process, not a gameplay verdict. Retain the widest useful record so later analysts can revisit questions that have not yet been formulated. Do not overwrite an earlier capture: add a dated version when sources change.

## Start here

- `collection.json`: original sources, byte hashes, scope, and replay backup location.
- `matches/<id>/index.json`: compact, readable scoreboard, per-player fields and coverage inventory.
- `matches/<id>/metadata.json.gz`: exact full API JSON, not a filtered export. Includes all players, samples, objective records, movement/health paths, damage matrix, items, death positions, custom statistics, and original IDs.
- `matches/<id>/metadata-original.zst`: exact Valve compressed protobuf metadata served by the API. Despite the source `.bz2` suffix, the payload has Zstandard magic bytes and passed `zstd -t`.
- `matches/<id>/schema.json.gz`: exact replay table/field schema supplied by the API. Schema availability is not evidence the server returned rows.
- `matches/<id>/salts.json`: original replay retrieval information.
- `matches/<id>/events/`: locally decoded gameplay message packets, split into independently decompressible NDJSON streams. `extraction.json` lists the selected types, including those not observed. These are packets, not deduplicated player actions.
- `matches/<id>/state/`: selected sampled player controller, pawn, and game-rules state (raw demo tick, positions, health, money, IDs, handles, and game clock fields). `extraction.json` lists fields actually observed.
- `matches/<id>/streams.json`: exact ordered parts, row counts, uncompressed hashes and tick extent per stream. Read parts in manifest order; zero rows in a selected type can also mean it was not present in the recording/filter/parser.
- `matches/<id>/retrieval/`: API query request and status evidence, including failures. No fabricated event results.
- `reference/`: factual hero/item ID dictionaries, patch/index and client-version context, exact API OpenAPI schema at collection. These are retrieval-date references, not confirmed versions for every match.
- `notes.md`: preliminary analyses and questions, separate from source observations.

## Original demos (complete binaries)

All three were downloaded over the original Valve replay HTTP endpoint, byte counted, SHA-256 hashed and successfully tested with `zstd -t`. The source URLs use `.dem.bz2`, but all payloads are Zstandard compressed; filenames in the private backup correctly use `.dem.zst`. SHA-256 proves identity against this capture, not publisher authenticity. They total 375,873,078 bytes; two exceed GitHub's standard 100 MiB individual file limit. The exact files are saved privately in the owner's ChatGPT Library under the names recorded in `collection.json` / each `index.json`, rather than bloating the public Git history or publishing raw player chat/userinfo. Use backup names and recorded digests to verify identity. Replay URLs may expire; the saved binary is the durable fallback. The raw public metadata contains the subject's public match/account identifiers; derived event/state exports select gameplay and deliberately exclude chat, typing, voice/userinfo and personal names.

## Verify or unpack

From the archive folder:

```sh
python tools/verify.py
```

Export a complete metadata file or a decoded replay stream, without fetching anything (choose an output path that does not exist):

```sh
python tools/unpack.py 153456172 metadata /tmp/match.json
```

```sh
python tools/unpack.py 153456172 damage /tmp/damage.ndjson
```

```sh
python tools/unpack.py 153456172 state /tmp/state.ndjson
```

The raw per-message packet tick is **not** automatically a match timestamp. Use clock landmarks, game rules state, pause history and round transitions to align it before comparing event and metadata time. Do not interpret an entity index, lobby slot, account ID or handle as interchangeable. Match metadata paths are nominal 1-second samples, not independent event timestamps. Preserve missing data as missing. Damage matrix group/source entries can double-count; choose one grouping and exclude unrelated stat types. The final sampled kill counters can differ from the final scoreboard. Bots, difficulty, modes, AFK periods and game duration are relevant confounds. Do not rank player readiness based on these three matches.

## Reproduce local parsing

The capture used Node 24 and `@deademx/deadlock@5.3.0` with its lockfile. Install in an isolated directory, not production app. Use a verified private demo backup. The extraction scripts read an uncompressed demo from stdin, write exclusively to new paths, and record completion/error and count metadata. `zstd` is required to decompress original binaries.

```sh
cd tools
```

```sh
npm ci --ignore-scripts
```

```sh
zstd -dc /path/to/match.dem.zst | node extract-events.mjs /tmp/new-events
```

```sh
zstd -dc /path/to/match.dem.zst | node extract-state.mjs /tmp/new-state.ndjson
```

The parser warned of an unknown string table `ActiveModifierHotEntries`, registered as raw by the parser. All three parses completed, but the selection is not a complete serialization of world state or input. Full replay binaries allow future expansion. Do not treat event counts as identical to scoreboard counts; messages can be repeated or use different scopes. State: samples are at least 64 demo ticks apart, fields missing from a snapshot are omitted. No invented data or claims about what the player knew, intended or saw.

## Collection record

- API parsed and raw metadata, replay schema, and salts: HTTP 200 for all three matches.
- Replay SQL request with 17 queries rejected (maximum 16); corrected quoted table names rejected; lower-case requests accepted, but all asynchronous jobs failed with table-not-found during planning. A single pawn probe also failed. All evidence retained. No repeated blind retries.
- Direct original replay download: HTTP 200, exact size, hash and Zstandard integrity checked. Original URL required HTTP; HTTPS attempts returned 503. Use hashes to compare to the acquired originals.
- Local offline parse of each replay succeeded for the selected gameplay message and state sets. No paid services, game-process access or live overlays. Archive only; no app changes, release or deployment.
