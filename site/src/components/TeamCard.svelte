<script>
  // In-match glance: pick the enemy team once (before or early in the match); the answer is one line to read.
  let { k } = $props();
  const STORE = 'dl-lab-enemy-team';
  const heroes = k.rows('SELECT id, name FROM hero ORDER BY name');
  const load = () => { try { return JSON.parse(localStorage.getItem(STORE)) || [] } catch { return [] } };
  let team = $state(load().filter(id => heroes.some(h => h.id === id)).slice(0, 6));
  let picking = $state(false);
  $effect(() => { try { localStorage.setItem(STORE, JSON.stringify(team)) } catch {} });
  const threats = $derived(team.length ? k.rows(`SELECT t.id, t.name, t.why, count(*) n FROM hero_threat ht JOIN threat t ON t.id = ht.threat_id
      WHERE ht.hero_id IN (${team.map(() => '?').join(',')}) GROUP BY t.id ORDER BY n DESC, t.ord`, team)
    .map(t => ({ ...t, answer: k.one('SELECT i.id, i.name, i.effect, i.category FROM threat_answer a JOIN item i ON i.id = a.item_id WHERE a.threat_id = ? ORDER BY a.pos', [t.id]) })) : []);
  const toggle = id => { team = team.includes(id) ? team.filter(x => x !== id) : team.length < 6 ? [...team, id] : team };
  const name = id => heroes.find(h => h.id === id)?.name;
</script>

<section class="card" aria-labelledby="team-h">
  <div class="head">
    <h2 id="team-h">Against this team</h2>
    <button class="pick" onclick={() => (picking = !picking)} aria-expanded={picking}>{picking ? 'Done' : team.length ? 'Change enemies' : 'Pick enemies'}</button>
  </div>
  {#if threats.length}
    {@const top = threats[0]}
    <p class="answer"><span class="buy">Buy</span> <a href={'#/item/' + top.answer.id}>{top.answer.name}</a></p>
    <p class="why">{top.name} from {top.n} of {team.length} enemies · {top.why}</p>
    {#if threats.length > 1}<p class="also">Also: {#each threats.slice(1) as t, i}{i ? ' · ' : ''}<a href={'#/item/' + t.answer.id}>{t.answer.name}</a> ({t.name.toLowerCase()}){/each}</p>{/if}
    <p class="label">Rule of thumb from the guide, not tested matchup advice.</p>
  {:else if !picking}
    <p class="empty">Pick the enemy heroes before the match. During the match, this card shows one item to buy.</p>
  {/if}
  {#if team.length && !picking}<p class="team">{team.map(name).join(', ')}</p>{/if}
  {#if picking}
    <div class="picker" role="group" aria-label="Enemy heroes ({team.length} of 6)">
      {#each heroes as h}<button aria-pressed={team.includes(h.id)} onclick={() => toggle(h.id)} disabled={!team.includes(h.id) && team.length >= 6}>{h.name}</button>{/each}
    </div>
    {#if team.length}<button class="clear" onclick={() => (team = [])}>Clear team</button>{/if}
  {/if}
</section>

<style>
  .card { background: var(--panel); border: 1px solid var(--line); border-radius: 14px; padding: 18px 20px; }
  .head { display: flex; justify-content: space-between; align-items: center; gap: 12px; }
  h2 { margin: 0; font-size: 1.1rem; color: var(--muted); text-transform: uppercase; letter-spacing: .08em; }
  .pick, .clear { background: #2c251f; border: 1px solid var(--line); border-radius: 8px; padding: 8px 14px; cursor: pointer; min-height: 44px; }
  .answer { font-size: clamp(1.8rem, 5vw, 2.6rem); font-weight: 800; margin: 12px 0 2px; line-height: 1.1; }
  .answer a { text-decoration: none; color: var(--accent); }
  .buy { color: var(--muted); font-weight: 600; }
  .why { margin: 0; font-size: 1.05rem; }
  .also { margin: 8px 0 0; color: var(--muted); }
  .label, .team { margin: 8px 0 0; color: var(--muted); font-size: .85rem; }
  .empty { color: var(--muted); }
  .picker { display: grid; grid-template-columns: repeat(auto-fill, minmax(130px, 1fr)); gap: 6px; margin-top: 12px; }
  .picker button { min-height: 44px; border-radius: 8px; border: 1px solid var(--line); background: var(--bg); cursor: pointer; }
  .picker button[aria-pressed='true'] { background: var(--accent); color: #1a120a; font-weight: 700; }
  .picker button:disabled { opacity: .4; cursor: default; }
  .clear { margin-top: 10px; }
</style>
