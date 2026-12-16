<script lang="ts">
  import Kind from './Kind.svelte';
  import type { Queries, StageItem } from '../lib/queries.ts';
  let { q, id }: { q: Queries; id: string } = $props();
  const h = $derived(q.hero(id));
  const abilities = $derived(q.abilities(id));
  const stages = $derived(Object.entries(Object.groupBy(q.build(id), (r: StageItem) => r.label)) as [string, StageItem[]][]);
  const claims = $derived(q.heroClaims(id));
  const threats = $derived(q.heroThreats(id));
</script>

{#if !h}<p>No hero “{id}”. <a href="#/">Home</a></p>{:else}
  <article>
    <h1>{h.name}</h1>
    <p class="sub">{h.role} · {h.weapon_class} · {h.mag}-round magazine</p>
    <div class="mix" role="img" aria-label="Build mix: weapon {h.mix_weapon}%, vitality {h.mix_vitality}%, spirit {h.mix_spirit}%">
      <span class="weapon" style="flex:{h.mix_weapon}"></span><span class="vitality" style="flex:{h.mix_vitality}"></span><span class="spirit" style="flex:{h.mix_spirit}"></span>
    </div>
    <p class="legend" aria-hidden="true"><b class="weapon">Weapon {h.mix_weapon}%</b> <b class="vitality">Vitality {h.mix_vitality}%</b> <b class="spirit">Spirit {h.mix_spirit}%</b></p>

    <h2>Abilities</h2>
    <ol class="abilities">{#each abilities as a}<li><strong>{a.name}</strong> — {a.effect}</li>{/each}</ol>
    <p class="note"><Kind kind="mechanic" /> Short summaries; check the in-game tooltip for numbers.</p>

    <h2>Build</h2>
    <div class="stages">
      {#each stages as [label, list]}<div><h3>{label}</h3><ul>{#each list as i}<li class={i.category.toLowerCase()}><a href={'#/item/' + i.id}>{i.name}</a></li>{/each}</ul></div>{/each}
    </div>

    <h2>How to play {h.name} <Kind kind="editorial" /></h2>
    {#each claims as c}<p><b>{c.field === 'loop' ? 'Plan' : 'When it goes wrong'}:</b> {c.text}</p>{/each}
    {#if threats.length}<p class="note">Enemies facing {h.name} see: {threats.map(t => t.name.toLowerCase()).join(', ')} (rule of thumb).</p>{/if}
    <p class="note"><a href={h.url} rel="noopener">Wiki page</a></p>
  </article>
{/if}

<style>
  h1 { font-size: 2.2rem; margin: 0; } h2 { margin: 28px 0 8px; font-size: 1.2rem; display: flex; gap: 10px; align-items: center; }
  .sub { color: var(--muted); margin: 4px 0 14px; }
  .mix { display: flex; gap: 2px; border-radius: 6px; overflow: hidden; height: 12px; max-width: 560px; }
  .mix .weapon { background: var(--weapon); } .mix .vitality { background: var(--vitality); } .mix .spirit { background: var(--spirit); }
  .legend { display: flex; flex-wrap: wrap; gap: 4px 14px; margin: 6px 0 0; font-size: .9rem; }
  .legend .weapon { color: var(--weapon); } .legend .vitality { color: var(--vitality); } .legend .spirit { color: var(--spirit); }
  .abilities { padding-left: 1.3em; } .abilities li { margin: 4px 0; }
  .stages { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px; }
  .stages h3 { font-size: .95rem; color: var(--muted); margin: 0 0 4px; }
  .stages ul { margin: 0; padding-left: 1.1em; }
  li.weapon::marker { color: var(--weapon); } li.vitality::marker { color: var(--vitality); } li.spirit::marker { color: var(--spirit); }
  .note { color: var(--muted); font-size: .9rem; display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
</style>
