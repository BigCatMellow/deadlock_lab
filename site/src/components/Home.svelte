<script lang="ts">
  import TeamCard from './TeamCard.svelte';
  import type { Queries } from '../lib/queries.ts';
  let { q }: { q: Queries } = $props();
  const heroes = $derived(q.heroList());
  const cats = $derived((['Weapon', 'Vitality', 'Spirit'] as const).map(c => [c, q.itemsByCategory(c)] as const));
</script>

<TeamCard {q} />

<section>
  <h2>Heroes</h2>
  <ul class="grid">{#each heroes as h}<li><a href={'#/hero/' + h.id}><strong>{h.name}</strong><small>{h.role}</small></a></li>{/each}</ul>
</section>
<section>
  <h2>Items</h2>
  <div class="cats">
    {#each cats as [c, list]}
      <div class={'cat ' + c.toLowerCase()}>
        <h3>{c}</h3>
        <ul>{#each list as i}<li><a href={'#/item/' + i.id}><span class="tier">T{i.tier}</span>{i.name}</a></li>{/each}</ul>
      </div>
    {/each}
  </div>
</section>

<style>
  section { margin-top: 32px; }
  h2 { font-size: 1.3rem; margin: 0 0 12px; }
  .grid { list-style: none; padding: 0; margin: 0; display: grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); gap: 8px; }
  .grid a { display: grid; padding: 10px 12px; background: var(--panel); border: 1px solid var(--line); border-radius: 10px; text-decoration: none; height: 100%; }
  .grid small { color: var(--muted); font-size: .85rem; }
  .cats { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 16px; }
  .cat ul { list-style: none; padding: 0; margin: 0; columns: 1; }
  .cat h3 { margin: 0 0 6px; }
  .weapon h3 { color: var(--weapon); } .vitality h3 { color: var(--vitality); } .spirit h3 { color: var(--spirit); }
  .cat a { display: flex; gap: 8px; padding: 3px 0; text-decoration: none; }
  .cat a:hover { text-decoration: underline; }
  .tier { color: var(--muted); font-variant-numeric: tabular-nums; width: 2.2em; flex: none; }
</style>
