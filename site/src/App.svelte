<script>
  import { openKnowledge } from './lib/db.js';
  import { createSearch } from './lib/search.js';
  import Search from './components/Search.svelte';
  import Home from './components/Home.svelte';
  import Hero from './components/Hero.svelte';
  import Item from './components/Item.svelte';

  let k = $state(null), search = $state(null), error = $state('');
  let hash = $state(location.hash);
  addEventListener('hashchange', () => { hash = location.hash; scrollTo(0, 0) });
  const route = $derived.by(() => { const [, kind, ...rest] = hash.replace(/^#\/?/, '#/').split('/'); return { kind: kind || '', id: decodeURIComponent(rest.join('/')) } });

  (async () => {
    try {
      // Hosts that won't serve .sqlite get the same bytes as base64 text (knowledge.sqlite.b64.txt).
      let res = await fetch('./knowledge.sqlite'), bytes;
      if (res.ok && !(res.headers.get('content-type') || '').includes('text/html')) bytes = await res.arrayBuffer();
      else { res = await fetch('./knowledge.sqlite.b64.txt'); if (!res.ok) throw new Error('knowledge base: HTTP ' + res.status); bytes = Uint8Array.from(atob((await res.text()).trim()), c => c.charCodeAt(0)) }
      k = await openKnowledge(bytes); search = createSearch(k);
    } catch (e) { error = String(e?.message || e) }
  })();
</script>

<header>
  <a class="brand" href="#/">Deadlock <span>Lab</span></a>
  {#if search}<Search {search} />{/if}
</header>
<main>
  {#if error}<p class="error" role="alert">Could not open the knowledge base: {error}</p>
  {:else if !k}<p class="loading" aria-live="polite">Loading…</p>
  {:else if route.kind === 'hero'}<Hero {k} id={route.id} />
  {:else if route.kind === 'item'}<Item {k} id={route.id} />
  {:else}<Home {k} />{/if}
</main>
<footer>Unofficial fan project. Game data from the companion's pinned snapshot; Deadlock is © Valve. Lab build — not the production companion.</footer>

<style>
  header { position: sticky; top: 0; z-index: 5; display: flex; gap: 16px; align-items: center; padding: 10px 18px; background: #14110fee; border-bottom: 1px solid var(--line); backdrop-filter: blur(6px); }
  .brand { font-weight: 800; font-size: 1.25rem; text-decoration: none; letter-spacing: .02em; white-space: nowrap; }
  .brand span { color: var(--accent); }
  main { max-width: 1100px; margin: 0 auto; padding: 20px 18px 48px; }
  footer { max-width: 1100px; margin: 0 auto; padding: 0 18px 32px; color: var(--muted); font-size: .85rem; }
  .error { color: #ff9a8a; }
  .loading { color: var(--muted); }
</style>
