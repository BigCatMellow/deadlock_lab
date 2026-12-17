# Initial analysis and future questions

These are preliminary readings of the three matches shared by the player. Identity: the subject is the only nonzero account ID in all three metadata records (slot 1); observations use that explicit association. The two Paradox matches were standard bot games with raw difficulty values 2 and 3 respectively. The Grey Talon game was Street Brawl, difficulty 2. Do not pool modes or difficulty as if equivalent.

| Match | Hero | Duration | Outcome | Scoreboard K/D/A | Hero damage (final sample) | Net worth |
|---|---|---:|---|---|---:|---:|
| 153456172 | Paradox | 76:06 | Win | 47/10/25 | 235,207 | 143,350 |
| 155637990 | Paradox | 36:03 | Loss | 8/6/5 | 25,858 | 41,150 |
| 155669512 | Grey Talon | 11:31 | Win | 13/1/7 | 29,602 | 22,400 |

## 153456172

- Final sampled K count 43 vs scoreboard 47; retain both. 36.3% of the allied sample hero damage, 56.8% of recorded boss damage, 70.6% scoreboard kill participation. Boss damage is the API category, not exclusively damage to one objective.
- Lowest team net worth; six neutral kills in final sample; summed death duration 689 seconds. Hero hit rate 2852/7922 = 36.0%, headshots/hits 779/2852 = 27.3%.
- Hypothesis to test: strong combat contribution relative to acquired resources, but conversion of fights into efficient progress and resource access may be weaker. The data alone does not prove bad rotations or farming decisions. Examine 10-30 minute window, and objective gains following engagements; account for living/dead availability.

## 155637990

- Subject reported being AFK. In metadata path, one nonzero position stays identical at full recorded health over indices 930–1365 inclusive (436 nominal seconds), and no hero damage or creep kill increment from the 15m to 20m sample. This is strong corroboration of inactivity; align sample and game clocks before claiming exact event time.
- Allied total net worth advantage at 15m +2,256, 20m −2,439, 25m −8,354. Coincides with absence, not proof of sole cause. Focus tactical evaluation on attended windows; do not count AFK or dead time as deliberate play.
- 16.6% share of allied hero damage, 39.1% share of allied boss-damage category; 325 of every 1000 scoreboard allied kills involved the subject (13/40). Hit rate 671/1652 = 40.6%; headshots/hits 186/671 = 27.7%. Final net worth lowest on team.

## 155669512

- Street Brawl three rounds, 3–0. Final sampled K count 11 vs scoreboard 13. Allied scoreboard kill participation 20/20, hero-damage share 41.6%. Accuracy against heroes 339/1100 = 30.8%, headshots/hits 54/339 = 15.9%.
- Damage matrix group values versus heroes: Bullet 24,271, Ability 5,331 (do not sum group and specific source rows). Death record 564s (9:24), killer slot 4 (Nurse Harrow), time-to-kill recorded 6.284s, respawn duration 30s. Total match damage from that opponent was 453; attribution of the death requires event-window data, not full-match totals.

## Research questions for subsequent analysts

- Can we infer a reliable demo tick → match time mapping, including pauses and Street Brawl rounds, using clocks and kill lists? Establish this before generating advice.
- Join hero slots to entities/handles over time and distinguish temporary observer pawns. Cross-check repeated/duplicated messages, damage flags and scoreboard totals rather than assuming every event is one distinct action.
- Which threats were plausibly visible to the player at the time? Replay-wide omniscience is not player perception. Infer with uncertainty; do not manufacture mental states.
- Identify economic idle windows conditional on availability, creep opportunity, movement and resource sources. Compare matched hero, patch, mode and difficulty. Compare opportunities after a successful fight against actual objective conversion.
- Measure aim by range and hero, ability sequences, positioning relative to team and threat, resource efficiency, survival and changes over time. Build confidence intervals with substantially more human matches; these bot games cannot establish ranked readiness.
- Use original replay backups to extract additional entity classes, per-tick snapshots, cooldowns, input activity, or missing event types if a future specific question requires them. Record extraction versions, coverage, errors and caveats.
