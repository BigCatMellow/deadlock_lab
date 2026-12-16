<script>
  // Status line plus result cards. Emits onchoose(record).
  let { list, empty, onchoose } = $props();
</script>

<div role="status" id="status" aria-live="polite">{list.length ? list.length + ' result(s)' : empty}</div><section id="results" aria-label="Lookup results">{#each list as r (r.id)}<article class="card"><span class="kind">{r.kind}</span>{#if r.patchDependent}<span class="badge">Patch-dependent</span>{/if}<h3>{r.name}</h3><p>{r.detail}</p><button onclick={() => onchoose(r)}>Choose {r.name}</button></article>{/each}</section>
