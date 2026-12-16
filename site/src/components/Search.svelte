<script lang="ts">
  import type { NameRow } from '../lib/queries.ts';
  import type { Result } from '../lib/search.ts';
  let { search }: { search: (q: string) => Result } = $props();
  let q = $state(''), open = $state(false), active = $state(-1), input: HTMLInputElement;
  const res = $derived(search(q));
  const groups = $derived(([
    ['Best match', res.exact ? [res.best] : []],
    ['For this need — suggestions', res.needs],
    ['Matches', [...(!res.exact && res.best ? [res.best] : []), ...res.matches].slice(0, 12)],
    ['Did you mean', res.suggestions],
  ] as [string, NameRow[]][]).filter(([, r]) => r.length));
  const flat = $derived(groups.flatMap(([, r]) => r));
  const href = (r: NameRow) => r.kind === 'ability' ? '#/hero/' + r.ref.split('/')[0] : `#/${r.kind}/${r.ref}`;
  function go(r: NameRow) { location.hash = href(r); open = false; q = ''; active = -1; input.blur() }
  function key(e: KeyboardEvent) {
    if (e.key === 'ArrowDown') { e.preventDefault(); active = Math.min(flat.length - 1, active + 1) }
    else if (e.key === 'ArrowUp') { e.preventDefault(); active = Math.max(-1, active - 1) }
    else if (e.key === 'Enter' && flat.length) { e.preventDefault(); go(flat[Math.max(0, active)]!) }
    else if (e.key === 'Escape') { if (q) q = ''; else { open = false; input.blur() } }
  }
  addEventListener('keydown', e => { if ((e.key === 'k' && (e.ctrlKey || e.metaKey)) || (e.key === '/' && document.activeElement?.tagName !== 'INPUT')) { e.preventDefault(); input.focus() } });
  $effect(() => { q; active = -1 });
  $effect(() => { if (active >= 0) document.getElementById('sr-' + active)?.scrollIntoView({ block: 'nearest' }) });
  const status = $derived(!q ? '' : flat.length ? `${flat.length} result${flat.length === 1 ? '' : 's'}` : 'Nothing found');
</script>

<div class="search" role="search">
  <input bind:this={input} bind:value={q} onfocus={() => (open = true)} onblur={() => setTimeout(() => (open = false), 150)} onkeydown={key}
    type="search" placeholder="Search heroes, items, abilities, or a need — Ctrl+K" aria-label="Search" autocomplete="off"
    role="combobox" aria-expanded={open && !!q} aria-controls="search-results" aria-activedescendant={active >= 0 ? 'sr-' + active : undefined}>
  <p class="sr" aria-live="polite">{status}</p>
  {#if open && q}
    <div id="search-results" class="results" role="listbox">
      {#each groups as [label, rows]}
        {@const gid = 'sg-' + (label.split(' ')[0] ?? '').toLowerCase()}
        <div class="group" class:need={label.startsWith('For')} role="group" aria-labelledby={gid}>
          <h3 id={gid}>{label}</h3>
          {#each rows as r}
            {@const i = flat.indexOf(r)}
            <a id={'sr-' + i} role="option" tabindex="-1" aria-selected={i === active} class:active={i === active} href={href(r)} onmousedown={e => { e.preventDefault(); go(r) }}>
              <strong>{r.name}</strong><small><b>{r.kind}</b> {r.detail}</small>
            </a>
          {/each}
        </div>
      {:else}<p class="none">Nothing found for “{q}”.</p>{/each}
    </div>
  {/if}
</div>

<style>
  .search { position: relative; flex: 1; max-width: 640px; }
  input { width: 100%; font: inherit; font-size: 1.05rem; padding: 10px 14px; border-radius: 10px; border: 1px solid var(--line); background: var(--panel); color: var(--text); }
  .results { position: absolute; left: 0; right: 0; top: calc(100% + 6px); max-height: 70vh; overflow: auto; background: var(--panel); border: 1px solid var(--line); border-radius: 12px; padding: 8px; box-shadow: 0 16px 40px #000a; }
  h3 { margin: 8px 8px 4px; font-size: .78rem; text-transform: uppercase; letter-spacing: .08em; color: var(--muted); }
  .need h3 { color: var(--accent); }
  a { display: grid; gap: 2px; padding: 8px 10px; border-radius: 8px; text-decoration: none; }
  a.active, a:hover { background: #2c251f; }
  small { color: var(--muted); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  small b { text-transform: capitalize; font-weight: 600; color: var(--text); margin-right: 4px; }
  .none { margin: 8px; color: var(--muted); }
  .sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); margin: 0; }
</style>
