// Search over the knowledge base. Order of rows, chosen from lab evidence (experiments/search-heldout):
// 1. an exact name, 2. items for a need ("For this need", labelled as suggestions),
// 3. full-text matches ranked by BM25 with names weighted 10x, 4. one-edit name suggestions only when nothing else matched.
import stop from './stopwords.json' with { type: 'json' };
import type { NameRow, Queries } from './queries.ts';

const STOP = new Set<string>(stop.words);
export const norm = (v: unknown): string => String(v ?? '').toLowerCase().normalize('NFKD').replace(/[^a-z0-9]+/g, ' ').trim();

export function oneEdit(a: string, b: string): boolean {
  if (a === b) return true;
  if (Math.abs(a.length - b.length) > 1) return false;
  if (a.length === b.length) {
    const d: number[] = [];
    for (let k = 0; k < a.length; k++) if (a[k] !== b[k]) d.push(k);
    const [i, j] = d;
    return d.length === 1 || (d.length === 2 && i !== undefined && j === i + 1 && a[i] === b[j] && a[j] === b[i]);
  }
  if (a.length > b.length) [a, b] = [b, a];
  let j = 0; while (j < a.length && a[j] === b[j]) j++;
  return a.slice(j) === b.slice(j + 1);
}
// Light stemmer for need words (the FTS index itself uses SQLite's porter stemmer).
export function stem(w: string): string {
  let x = w;
  if (x.length > 4 && x.endsWith('eed')) return x.slice(0, -1);
  if (x.length > 5 && x.endsWith('ing')) x = x.slice(0, -3); else if (x.length > 4 && x.endsWith('ed')) x = x.slice(0, -2);
  else if (x.length > 4 && x.endsWith('es')) x = x.slice(0, -2); else if (x.length > 3 && x.endsWith('s')) x = x.slice(0, -1);
  if (x !== w && x.length > 3 && x.at(-1) === x.at(-2) && !'aeiou'.includes(x.at(-1)!)) x = x.slice(0, -1);
  return x;
}
const terms = (t: string) => norm(t).split(' ').filter(w => w && !STOP.has(w)).map(stem);
const SELF = new Set(['my', 'me', 'i', 'myself', 'team', 'teammate', 'teammates', 'ally', 'allies', 'self', 'own']);
const ENEMY = new Set(['they', 'their', 'them', 'enemy', 'enemies', 'against', 'stop', 'counter']);

export interface Options { orFallback: boolean; needCoverage: number }
// Tuned on spent held-out sets 1–3 (variant V2): no OR fallback; a need suggestion must cover half the query's content words.
export const DEFAULTS: Options = { orFallback: false, needCoverage: 0.5 };
export interface Result { best: NameRow | null; exact: boolean; needs: NameRow[]; matches: NameRow[]; suggestions: NameRow[]; rows: NameRow[] }
type Named = NameRow & { n: string };

export function createSearch(q: Queries, opts: Partial<Options> = {}): (input: string) => Result {
  const o = { ...DEFAULTS, ...opts };
  const names: Named[] = q.names().map(r => ({ ...r, n: norm(r.name) }));
  const items = q.itemsForNeeds().map(i => ({ ...i, tags_: new Set(terms(i.tags)), effect_: new Set(terms(i.effect)) }));
  const purposes = q.purposes().map(p => ({ ...p,
    words: new Set(terms(p.label + ' ' + p.pattern.replace(/\(\?!(?:[^()]|\([^)]*\))*\)/g, ' ').replace(/\\b|\(\?[:!]|[()|?*.\\]/g, ' '))),
    items: new Set(q.purposeItems(p.id)) }));
  const threats = q.threats().map(t => ({ ...t, words: new Set(terms(t.name + ' ' + t.why)), items: new Set(q.threatItems(t.id)) }));
  const byRef = new Map(names.map(r => [r.kind + ':' + r.ref, r]));

  function needs(text: string): Named[] {
    const raw = norm(text).split(' '), qt = [...new Set(terms(text))];
    if (!qt.length) return [];
    const selfOnly = raw.some(w => SELF.has(w)) && !raw.some(w => ENEMY.has(w));
    return items.map((it, order) => {
      if (selfOnly && /\banti heal\b/i.test(it.tags)) return { it, s: 0, order, cover: 0 };
      let s = 0; const hit = new Set<string>();
      for (const t of qt) { if (it.tags_.has(t)) { s += 2; hit.add(t) } if (it.effect_.has(t)) { s += 1; hit.add(t) } }
      for (const p of purposes) if (p.items.has(it.id)) for (const t of qt) if (p.words.has(t)) { s += 2; hit.add(t) }
      if (!selfOnly) for (const th of threats) if (th.items.has(it.id)) for (const t of qt) if (th.words.has(t)) { s += 3; hit.add(t) }
      return { it, s, order, cover: hit.size / qt.length };
    }).filter(x => x.s >= 2 && x.cover >= o.needCoverage).sort((a, b) => b.s - a.s || a.order - b.order).slice(0, 3)
      .map(x => byRef.get('item:' + x.it.id)).filter((r): r is Named => !!r);
  }
  function fts(text: string, allowOr: boolean): Named[] {
    const all = norm(text).split(' ').filter(Boolean), content = all.filter(t => !STOP.has(t)), toks = content.length ? content : all;
    if (!toks.length) return [];
    const run = (op: string) => q.fts(toks.map(t => `"${t}"*`).join(op));
    let r = run(' AND ');
    if (!r.length && o.orFallback && allowOr && toks.length > 1) r = run(' OR ');
    return r.map(x => byRef.get(x.kind + ':' + x.ref)).filter((x): x is Named => !!x);
  }
  return function search(input: string): Result {
    // Long pastes are cut to 100 characters (8 words at most), so typing stays fast.
    const text = String(input ?? '').slice(0, 100).split(/\s+/).slice(0, 8).join(' ');
    const n = norm(text);
    if (!n) return { best: null, exact: false, needs: [], matches: [], suggestions: [], rows: [] };
    const best = names.find(r => r.n === n) ?? (n.length >= 2 ? names.find(r => r.n.startsWith(n)) : undefined) ?? null;
    const exact = !!best && best.n === n;
    const need = n.length >= 3 ? needs(text).filter(r => r !== best) : [];
    const seen = new Set<Named>([...(best ? [best] : []), ...need]);
    const matches = n.length >= 2 ? fts(text, !need.length).filter(r => !seen.has(r)) : [];
    const suggestions = !best && !need.length && !matches.length && n.length >= 5 ? names.filter(r => oneEdit(n, r.n)).slice(0, 5) : [];
    const rows = exact && best ? [best, ...need, ...matches] : [...need, ...(best ? [best] : []), ...matches];
    return { best, exact, needs: need, matches, suggestions, rows: [...rows, ...suggestions] };
  };
}
