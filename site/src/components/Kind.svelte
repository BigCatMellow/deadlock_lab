<script lang="ts">
  // Says what kind of statement the text next to it is (lab epistemic classes), in plain words.
  let { kind }: { kind: string } = $props();
  const label: Record<string, string> = { mechanic: 'Game effect · summary, not verified', editorial: 'Guide opinion', 'patch-value': 'Patch number', empirical: 'Measured', hypothesis: 'Untested idea', unknown: 'Unclear' };
</script>
<span class="kind {kind}" title="What kind of statement this is">{label[kind] || kind}</span>
<style>
  .kind { display: inline-block; font-size: .72rem; text-transform: uppercase; letter-spacing: .06em; padding: 2px 8px; border-radius: 999px; border: 1px solid var(--line); color: var(--muted); white-space: nowrap; }
  .editorial { border-color: #8a6a3a; color: #e8c58a; }
  .mechanic { border-color: #3f5f6a; color: #9fd0dd; }
</style>
