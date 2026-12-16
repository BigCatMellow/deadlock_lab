# Split-and-label task (same for both raters)

For each string in strings.json, split it into atomic claims (one statement of one kind each), keeping the author's meaning. Do not add claims that are not in the text. Label each atomic claim with exactly one class from RUBRIC.md.

Output JSON: `[{"id": "s01", "claims": [{"text": "...", "class": "..."}]}, ...]`, one entry per string, in order.
