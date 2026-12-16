<script lang="ts">
  import Kind from './Kind.svelte';
  import type { Queries } from '../lib/queries.ts';
  let { q, id }: { q: Queries; id: string } = $props();
  const i = $derived(q.item(id));
  const purposes = $derived(q.itemPurposes(id));
  const answers = $derived(q.itemAnswers(id));
  const builds = $derived(q.itemBuilds(id));
</script>

{#if !i}<p>No item “{id}”. <a href="#/">Home</a></p>{:else}
  <article>
    <h1>{i.name}</h1>
    <p class="sub {i.category.toLowerCase()}">{i.category} · tier {i.tier}{i.limited ? ' · limited' : ''}</p>
    <p class="effect">{i.effect}</p>
    <p class="note"><Kind kind="mechanic" /> Check the in-game tooltip for exact numbers.</p>
    {#if purposes.length}<p class="chips">{#each purposes as p}<span>{p.label}</span>{/each}</p>{/if}
    {#if answers.length}<h2>Answers <Kind kind="editorial" /></h2><ul>{#each answers as a}<li>{a.name}: {a.why}</li>{/each}</ul>{/if}
    <h2>In builds for {builds.length} hero{builds.length === 1 ? '' : 'es'} <Kind kind="editorial" /></h2>
    {#if builds.length}<ul class="builds">{#each builds as b}<li><a href={'#/hero/' + b.id}>{b.name}</a> <small>{b.label}</small></li>{/each}</ul>
    {:else}<p class="note">No hero build in the guide uses it.</p>{/if}
    <p class="note"><a href={i.url} rel="noopener">Wiki page</a></p>
  </article>
{/if}

<style>
  h1 { font-size: 2.2rem; margin: 0; } h2 { margin: 28px 0 8px; font-size: 1.2rem; display: flex; gap: 10px; align-items: center; }
  .sub { margin: 4px 0 12px; font-weight: 700; } .weapon { color: var(--weapon); } .vitality { color: var(--vitality); } .spirit { color: var(--spirit); }
  .effect { font-size: 1.3rem; margin: 0; }
  .note { color: var(--muted); font-size: .9rem; display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
  .chips { display: flex; flex-wrap: wrap; gap: 6px; } .chips span { background: #2c251f; border-radius: 999px; padding: 3px 10px; font-size: .85rem; }
  .builds { columns: 2 220px; padding-left: 1.1em; } .builds small { color: var(--muted); }
</style>
