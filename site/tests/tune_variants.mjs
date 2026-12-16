import { readFileSync } from 'node:fs';
import { openKnowledge } from '../src/lib/db.js';
import { createSearch } from '../src/lib/search.js';
const k = await openKnowledge(readFileSync(new URL('../public/knowledge.sqlite', import.meta.url)));
const H = new URL("../../experiments/search-heldout/", import.meta.url).pathname;
const sets = ['queries.json', 'heldout-2/queries.json', 'heldout-3/queries.json'].map(f => JSON.parse(readFileSync(H + f)));
const variants = { V0: { orFallback: true, needCoverage: 0 }, V1_noOR: { orFallback: false, needCoverage: 0 }, V2_noOR_cov50: { orFallback: false, needCoverage: 0.5 }, V3_noOR_cov67: { orFallback: false, needCoverage: 0.67 }, V4_OR_cov50: { orFallback: true, needCoverage: 0.5 } };
for (const [name, o] of Object.entries(variants)) {
  const s = createSearch(k, o); const T = { found: 0, top1: 0, negFP: 0, intent: 0, wrongOnly: 0, exactTop1: 0 };
  for (const set of sets) for (const q of set) {
    const r = s(q.q).rows.slice(0, 15).map(x => x.kind + ':' + x.ref);
    const tg = new Set(q.targets.map(t => t.group + ':' + t.id)), ac = new Set(q.acceptable.map(t => t.group + ':' + t.id));
    if (q.category === 'negative' || q.category === 'intent-unsupported') { T.negFP += r.some(x => !ac.has(x)); continue }
    const pos = r.findIndex(x => tg.has(x)) + 1; T.found += pos > 0; T.top1 += pos === 1;
    if (q.category === 'exact') T.exactTop1 += pos === 1;
    if (q.category === 'intent') { T.intent += pos > 0; T.wrongOnly += r.length > 0 && !r.some(x => tg.has(x) || ac.has(x)) }
  }
  console.log(name.padEnd(16), JSON.stringify(T));
}
