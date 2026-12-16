// Search over the knowledge base. Order of rows, chosen from lab evidence (experiments/search-heldout):
// 1. an exact name, 2. items for a need ("For this need", labelled as suggestions),
// 3. full-text matches ranked by BM25 with names weighted 10x, 4. one-edit name suggestions only when nothing else matched.
import stop from './stopwords.json' with { type: 'json' };
const STOP = new Set(stop.words);
export const norm = v => String(v ?? '').toLowerCase().normalize('NFKD').replace(/[^a-z0-9]+/g, ' ').trim();

export function oneEdit(a, b) {
  if (a === b) return true; if (Math.abs(a.length - b.length) > 1) return false;
  if (a.length === b.length) { const d = []; for (let k = 0; k < a.length; k++) if (a[k] !== b[k]) d.push(k); return d.length === 1 || (d.length === 2 && d[1] === d[0] + 1 && a[d[0]] === b[d[1]] && a[d[1]] === b[d[0]]) }
  if (a.length > b.length) [a, b] = [b, a]; let j = 0; while (j < a.length && a[j] === b[j]) j++; return a.slice(j) === b.slice(j + 1);
}
// Light stemmer for need words (the FTS index itself uses SQLite's porter stemmer).
export function stem(w) {
  let x = w; if (x.length > 4 && x.endsWith('eed')) return x.slice(0, -1);
  if (x.length > 5 && x.endsWith('ing')) x = x.slice(0, -3); else if (x.length > 4 && x.endsWith('ed')) x = x.slice(0, -2);
  else if (x.length > 4 && x.endsWith('es')) x = x.slice(0, -2); else if (x.length > 3 && x.endsWith('s')) x = x.slice(0, -1);
  if (x !== w && x.length > 3 && x.at(-1) === x.at(-2) && !'aeiou'.includes(x.at(-1))) x = x.slice(0, -1);
  return x;
}
const terms = t => norm(t).split(' ').filter(w => w && !STOP.has(w)).map(stem);
const SELF = new Set(['my', 'me', 'i', 'myself', 'team', 'teammate', 'teammates', 'ally', 'allies', 'self', 'own']);
const ENEMY = new Set(['they', 'their', 'them', 'enemy', 'enemies', 'against', 'stop', 'counter']);

// Tuned on spent held-out sets 1–3 (variant V2): no OR fallback; a need suggestion must cover half the query's content words.
export const DEFAULTS = { orFallback: false, needCoverage: 0.5 };
export function createSearch(k, opts = {}) {
  const o = { ...DEFAULTS, ...opts };
  const names = [
    ...k.rows("SELECT 'hero' kind, id ref, name, role detail FROM hero ORDER BY name"),
    ...k.rows("SELECT 'item' kind, id ref, name, effect detail FROM item ORDER BY name"),
    ...k.rows("SELECT 'ability' kind, a.id ref, a.name, h.name || ' — ' || a.effect detail FROM ability a JOIN hero h ON h.id = a.hero_id ORDER BY a.name"),
  ].map(r => ({ ...r, n: norm(r.name) }));
  const items = k.rows('SELECT id, name, tags, effect FROM item').map(i => ({ ...i, tags_: new Set(terms(i.tags)), effect_: new Set(terms(i.effect)) }));
  const purposes = k.rows('SELECT id, label, pattern FROM purpose').map(p => ({ ...p, words: new Set(terms(p.label + ' ' + p.pattern.replace(/\(\?!(?:[^()]|\([^)]*\))*\)/g, ' ').replace(/\\b|\(\?[:!]|[()|?*.\\]/g, ' '))), items: new Set(k.rows('SELECT item_id FROM item_purpose WHERE purpose_id = ?', [p.id]).map(r => r.item_id)) }));
  const threats = k.rows('SELECT id, name, why FROM threat').map(t => ({ ...t, words: new Set(terms(t.name + ' ' + t.why)), items: new Set(k.rows('SELECT item_id FROM threat_answer WHERE threat_id = ?', [t.id]).map(r => r.item_id)) }));
  const byRef = new Map(names.map(r => [r.kind + ':' + r.ref, r]));

  function needs(q) {
    const raw = norm(q).split(' '), qt = [...new Set(terms(q))]; if (!qt.length) return [];
    const selfOnly = raw.some(w => SELF.has(w)) && !raw.some(w => ENEMY.has(w));
    return items.map((it, order) => {
      if (selfOnly && /\banti heal\b/i.test(it.tags)) return { it, s: 0, order };
      let s = 0; const hit = new Set();
      for (const t of qt) { if (it.tags_.has(t)) { s += 2; hit.add(t) } if (it.effect_.has(t)) { s += 1; hit.add(t) } }
      for (const p of purposes) if (p.items.has(it.id)) for (const t of qt) if (p.words.has(t)) { s += 2; hit.add(t) }
      if (!selfOnly) for (const th of threats) if (th.items.has(it.id)) for (const t of qt) if (th.words.has(t)) { s += 3; hit.add(t) }
      return { it, s, order, cover: hit.size / qt.length };
    }).filter(x => x.s >= 2 && x.cover >= o.needCoverage).sort((a, b) => b.s - a.s || a.order - b.order).slice(0, 3).map(x => byRef.get('item:' + x.it.id));
  }
  function fts(q, allowOr) {
    const all = norm(q).split(' ').filter(Boolean), content = all.filter(t => !STOP.has(t)), toks = content.length ? content : all;
    if (!toks.length) return [];
    const run = op => k.rows(`SELECT kind, ref, bm25(search, 0, 0, 10, 1) score FROM search WHERE search MATCH ? ORDER BY score LIMIT 30`, [toks.map(t => `"${t}"*`).join(op)]);
    let r = run(' AND '); if (!r.length && o.orFallback && allowOr && toks.length > 1) r = run(' OR ');
    return r.map(x => byRef.get(x.kind + ':' + x.ref)).filter(Boolean);
  }
  return function search(input) {
    // Long pastes are cut to 100 characters (8 words at most), so typing stays fast.
    const q = String(input ?? '').slice(0, 100).split(/\s+/).slice(0, 8).join(' ');
    const n = norm(q); if (!n) return { best: null, needs: [], matches: [], suggestions: [], rows: [] };
    const best = names.find(r => r.n === n) || (n.length >= 2 ? names.find(r => r.n.startsWith(n)) : null) || null;
    const exact = best && best.n === n;
    const need = n.length >= 3 ? needs(q).filter(r => r !== best) : [];
    const seen = new Set([best, ...need].filter(Boolean));
    const matches = n.length >= 2 ? fts(q, !need.length).filter(r => !seen.has(r)) : [];
    const suggestions = !best && !need.length && !matches.length && n.length >= 5 ? names.filter(r => oneEdit(n, r.n)).slice(0, 5) : [];
    const rows = exact ? [best, ...need, ...matches] : [...need, ...(best ? [best] : []), ...matches];
    return { best, exact, needs: need, matches, suggestions, rows: [...rows, ...suggestions] };
  };
}
