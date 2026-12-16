<script>
  import { tick } from 'svelte';
  import { fixtures, lookup } from './lookup.js';
  import LookupResults from './LookupResults.svelte';
  import TrialTimer from './TrialTimer.svelte';

  const categories = ['Hero', 'Item', 'Concept'];
  let mode = $state('browse');
  let category = $state('');
  let query = $state('');
  let hidePatch = $state(false);
  let queryInput;
  let timer;

  const list = $derived(
    (mode === 'search' ? lookup(fixtures, query) : fixtures.filter((r) => r.kind === category)).filter((r) => !(hidePatch && r.patchDependent))
  );
  const empty = $derived(
    mode === 'browse' && !category ? 'Choose a category.' : mode === 'search' && !query.trim() ? 'Enter a search term.' : 'No matches.'
  );

  async function focusQueryIfSearch() {
    if (mode !== 'search') return;
    await tick(); // the search panel must be un-hidden in the DOM before it can take focus
    queryInput.focus();
  }
  function setMode(next) {
    if (next !== mode) timer.count();
    mode = next;
    focusQueryIfSearch();
  }
  function pickCategory(k) {
    timer.count();
    category = k;
  }
  function clearInputs() {
    category = '';
    query = '';
  }
</script>

<h1>Lookup experiment</h1><p>Deadlock Lab · synthetic fixture, not game advice.</p>
<p>Compare browsing by category with a universal search. Both modes use the same six example records. No data leaves this page.</p>
<h2>Choose interaction</h2><div class="bar" aria-label="Interaction mode"><button id="browseMode" aria-pressed={String(mode === 'browse')} onclick={() => setMode('browse')}>Browse</button><button id="searchMode" aria-pressed={String(mode === 'search')} onclick={() => setMode('search')}>Search</button></div>
<label class="filter"><input id="hidePatch" type="checkbox" bind:checked={hidePatch} onchange={() => timer.count()}>Hide patch-dependent</label>
<div id="browse" hidden={mode !== 'browse'}><div class="bar" id="categories" aria-label="Categories">{#each categories as k}<button aria-pressed={String(category === k)} onclick={() => pickCategory(k)}>{k}</button>{/each}</div></div>
<div id="search" hidden={mode !== 'search'}><label for="query">Search names, effects or common terms</label><input id="query" type="search" autocomplete="off" placeholder="Example: anti heal" bind:this={queryInput} bind:value={query} oninput={() => timer.count()}></div>
<LookupResults {list} {empty} onchoose={(r) => timer.finish(mode, r.id)} />
<h2>Trial controls</h2><p><small>Click Start immediately before a task. Click the matching result's Choose button to stop. Record results manually; timing is local and is not saved.</small></p>
<TrialTimer bind:this={timer} onstart={() => { clearInputs(); focusQueryIfSearch(); }} onreset={clearInputs} />
