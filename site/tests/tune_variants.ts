// Compare search variants on the spent held-out sets 1–3 (tuning only; see PREREG-SET4.md).
// Usage: node tests/tune_variants.ts
import { readFileSync } from 'node:fs';
import { openKnowledge } from '../src/lib/db.ts';
import { queries } from '../src/lib/queries.ts';
import { createSearch, type Options } from '../src/lib/search.ts';
interface Ref { group: string; id: string }
interface Query { q: string; category: string; targets: Ref[]; acceptable: Ref[] }
const k = await openKnowledge(readFileSync(new URL('../public/knowledge.sqlite', import.meta.url)));
const H = new URL('../../experiments/search-heldout/', import.meta.url);
const sets = ['queries.json', 'heldout-2/queries.json', 'heldout-3/queries.json'].map(f => JSON.parse(readFileSync(new URL(f, H), 'utf8')) as Query[]);
const variants: Record<string, Options> = { V0: { orFallback: true, needCoverage: 0 }, V1_noOR: { orFallback: false, needCoverage: 0 }, V2_noOR_cov50: { orFallback: false, needCoverage: 0.5 },
  V3_noOR_cov67: { orFallback: false, needCoverage: 0.67 }, V4_OR_cov50: { orFallback: true, needCoverage: 0.5 } };
const key = (t: Ref) => t.group + ':' + t.id;
for (const [name, o] of Object.entries(variants)) {
  const s = createSearch(queries(k), o); const T = { found: 0, top1: 0, negFP: 0, intent: 0, wrongOnly: 0, exactTop1: 0 };
  for (const set of sets) for (const q of set) {
    const r = s(q.q).rows.slice(0, 15).map(x => x.kind + ':' + x.ref);
    const tg = new Set(q.targets.map(key)), ac = new Set(q.acceptable.map(key));
    if (q.category === 'negative' || q.category === 'intent-unsupported') { T.negFP += Number(r.some(x => !ac.has(x))); continue }
    const pos = r.findIndex(x => tg.has(x)) + 1; T.found += Number(pos > 0); T.top1 += Number(pos === 1);
    if (q.category === 'exact') T.exactTop1 += Number(pos === 1);
    if (q.category === 'intent') { T.intent += Number(pos > 0); T.wrongOnly += Number(r.length > 0 && !r.some(x => tg.has(x) || ac.has(x))) }
  }
  console.log(name.padEnd(16), JSON.stringify(T));
}
