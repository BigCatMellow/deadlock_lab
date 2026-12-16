# Experiment 08 — Public aggregate match data vs editorial "answers" (pre-registered, BLOCKED)

Owner direction (2026-12-16): proceed with the operator's lean. The trial is read-only and uses aggregate data only. No account, no API key, no player IDs (`account_ids` is never used), and no raw data committed, only derived aggregate numbers with attribution.

**Status: blocked by this session's network allowlist.** The shell's request to `data.deadlock-api.com` was refused (proxy 403). Running this needs `api.deadlock-api.com` (and `assets.deadlock-api.com` for item and hero IDs) on the allowed-domains list. No browser or other workaround was used.

Source terms (checked 2026-12-16):
- The API describes itself as free and open.
- The data-dump page states no licence.
- The only terms of service found cover the separate paid live-events API.
- Rate limits are per IP. Requests without a key are allowed but get a smaller share of the queue.

Question: for each of the incumbent's five threats (`threat-answer.js`), do the editorial answer items show a higher win rate against enemies who bring that threat than other items of the same tier? This is association only, never causation: buyers differ, so it cannot be advice.

Method:
- Enemy sets come from the incumbent's own `heroThreats` rule.
- One query per threat to `GET /v1/analytics/item-stats` with `enemy_hero_ids=<set>`, the default 30-day window, `game_mode=normal` and `min_matches=200`.
- For each answer item: its win rate and a Wilson 95% interval, the median win rate of same-tier items in the same query, and the difference.
- Repeat once with `min_average_badge` set to the median badge, to check stability across ranks.

Decision rule, fixed in advance:
- An editorial answer is **consistent** if its interval lies above the same-tier median.
- It is **contradicted** if the interval lies below.
- Otherwise it is **unresolved**.

The output is a table for the owner, not a change to the companion. Changing in-app advice would need its own review.
