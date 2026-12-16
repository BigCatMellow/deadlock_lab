// Score incumbent UI results and candidate top-row/fallback designs on the frozen held-out set.
// Usage: node score.cjs <incumbent_checkout> <libs_dir_with_minisearch_and_fuse> [queries.json ui.json] > scores.json
// Candidates were specified before the held-out results were inspected; see README.
const fs = require("node:fs"), path = require("node:path"), crypto = require("node:crypto"), assert = require("node:assert/strict");
const [rootArg, libsArg, qArg, uiArg] = process.argv.slice(2); const root = path.resolve(rootArg), libs = path.resolve(libsArg);
const MSMod = require(path.join(libs, "node_modules/minisearch/dist/cjs/index.cjs")); const MiniSearch = MSMod.default || MSMod;
const FuseMod = require(path.join(libs, "node_modules/fuse.js")); const Fuse = FuseMod.default || FuseMod;
const here = __dirname;
const pinned = { heroes: "59350f1fa400a6db2f7999ee7b716fa05f372b1e", items: "e5801ea5e0dfd9f823e473765754a9f7d19bec20" };
const read = (f, sha) => { const d = fs.readFileSync(path.join(root, "src/data", f)); const a = crypto.createHash("sha1").update("blob " + d.length + "\0").update(d).digest("hex"); assert.equal(a, sha, f); return JSON.parse(d) };
const heroes = read("heroes.json", pinned.heroes), items = read("items.json", pinned.items);
const queries = JSON.parse(fs.readFileSync(qArg ? path.resolve(qArg) : path.join(here, "queries.json")));
const ui = JSON.parse(fs.readFileSync(uiArg ? path.resolve(uiArg) : path.join(here, "ui_incumbent.json")));
assert.equal(ui.rows.length, queries.length);
const norm = v => String(v ?? "").toLowerCase().normalize("NFKD").replace(/[^a-z0-9]+/g, " ").trim();
// Same reduced record text as experiments/search-relevance/probe.cjs.
const cats = { Orange: "Weapon", Green: "Vitality", Purple: "Spirit" };
const records = [...heroes.map(h => ({ group: "hero", id: h.id, name: h.name, text: [h.name, h.weapon, h.weaponClass, h.role, h.loop, h.counter, h.tags.join(" "), h.abilities.map(a => a.name + " " + a.effect).join(" "), h.stages.flatMap(s => s.items).join(" "), h.burst ? "burst rifle" : ""].join(" ") })),
  ...items.map(i => ({ group: "item", id: i.id, name: i.name, text: [i.name, i.tags, i.effect, i.color, cats[i.color]].join(" ") })),
  ...heroes.flatMap(h => h.abilities.map(a => ({ group: "ability", id: h.id + "/" + a.id, name: a.name, text: a.name + " " + a.effect, hero: h.name })))];
records.forEach((r, i) => r.key = i);
// Map incumbent UI rows to ids.
const byName = (g, n) => records.find(r => r.group === g && r.name === n);
function uiRowId(row) {
  if (row.group === "ability") { const hero = row.reason.split(" — ")[0]; const r = records.find(x => x.group === "ability" && x.name === row.name && x.hero === hero); return r && r.id }
  if (row.group === "hero" || row.group === "item") { const r = byName(row.group, row.name); return r && r.id }
  return null;
}
for (const r of ui.rows) for (const v of r.visible) { v.id = uiRowId(v); if ((v.group === "hero" || v.group === "item" || v.group === "ability")) assert.ok(v.id, "unmapped " + JSON.stringify(v)) }
// One-edit check from probe.cjs.
function oneEdit(a, b) { if (a === b) return true; if (Math.abs(a.length - b.length) > 1) return false; if (a.length === b.length) { const d = []; for (let k = 0; k < a.length; k++) if (a[k] !== b[k]) d.push(k); return d.length === 1 || (d.length === 2 && d[1] === d[0] + 1 && a[d[0]] === b[d[1]] && a[d[1]] === b[d[0]]) } if (a.length > b.length) [a, b] = [b, a]; let j = 0; while (j < a.length && a[j] === b[j]) j++; return a.slice(j) === b.slice(j + 1) }
// Fixed a-priori library options (documented defaults/examples), not tuned on this set.
const ms = new MiniSearch({ fields: ["name", "text"], storeFields: [], idField: "key" });
ms.addAll(records);
const msOpts = { prefix: true, fuzzy: 0.2, boost: { name: 2 } };
const fuse = new Fuse(records, { keys: [{ name: "name", weight: 2 }, { name: "text", weight: 1 }], ignoreLocation: true });
const KEY = t => t.group + ":" + t.id;
const top = (list, n) => list.slice(0, n).map(r => ({ group: r.group, id: r.id, name: r.name }));
const strip = rows => rows.map(v => ({ group: v.group, id: v.id, name: v.name }));
function bestMatch(q) { const n = norm(q); if (!n) return []; const ex = records.filter(r => norm(r.name) === n); if (ex.length) return top(ex, 1); if (n.length < 2) return []; const pre = records.filter(r => norm(r.name).startsWith(n)); return top(pre, 1) }
// Post-hoc control suggested by independent review (not pre-specified): drop standard stop words,
// then any-term match on record text, ranked by matched-term count. Only when C2 shows nothing.
const STOP = new Set(JSON.parse(fs.readFileSync(path.join(here, "stopwords.json"))).words);
function anyTerm(q) { const ts = norm(q).split(" ").filter(t => t && !STOP.has(t)); if (!ts.length) return []; return records.map(r => ({ r, n: ts.filter(t => norm(r.text).includes(t)).length })).filter(x => x.n > 0).sort((a, b) => b.n - a.n || a.r.key - b.r.key).map(x => x.r) }
// C6 purpose ranking, pre-registered in PURPOSE.md before the intent set in heldout-2/ was written.
const stem = w => w.length > 5 && w.endsWith("ing") ? w.slice(0, -3) : w.length > 4 && w.endsWith("ed") ? w.slice(0, -2) : w.length > 4 && w.endsWith("es") ? w.slice(0, -2) : w.length > 3 && w.endsWith("s") ? w.slice(0, -1) : w;
const terms = t => norm(t).split(" ").filter(w => w && !STOP.has(w)).map(stem);
const taBuf = fs.readFileSync(path.join(root, "src/features/threat-answer.js")); assert.equal(crypto.createHash("sha1").update("blob " + taBuf.length + "\0").update(taBuf).digest("hex"), "db1c75bd5c24c993c7206cbcf4c67d837fb39ab2", "threat-answer.js blob"); const taSrc = taBuf.toString("utf8");
const THREATS = [...taSrc.matchAll(/\{ id: '(\w+)', name: '([^']+)', color: '[^']+', why: '([^']+)', items: \[([^\]]+)\] \}/g)].map(m => ({ words: new Set(terms(m[2] + " " + m[3])), items: [...m[4].matchAll(/'([^']+)'/g)].map(x => x[1]) }));
assert.equal(THREATS.length, 5);
const itemRecs = records.filter(r => r.group === "item").map(r => { const it = items.find(i => i.id === r.id); return { r, tags: new Set(terms(it.tags)), effect: new Set(terms(it.effect)) } });
function purpose(q) {
  const qt = [...new Set(terms(q))]; if (!qt.length) return [];
  const scored = itemRecs.map(x => { let s = 0; for (const t of qt) { if (x.tags.has(t)) s += 2; if (x.effect.has(t)) s += 1 } for (const th of THREATS) if (th.items.includes(x.r.name)) s += 3 * qt.filter(t => th.words.has(t)).length; return { r: x.r, s } });
  return scored.filter(x => x.s >= 2).sort((a, b) => b.s - a.s || a.r.key - b.r.key).slice(0, 3).map(x => x.r);
}
// C7 (pre-registered in PURPOSE-C7.md before heldout-3 was written): C6 with four generic fixes.
const uxPath = path.join(root, "src/features/usability.js"); const uxBuf = fs.readFileSync(uxPath);
assert.equal(crypto.createHash("sha1").update("blob " + uxBuf.length + "\0").update(uxBuf).digest("hex"), "a635455030d6a93c46e3d2c4a673f420974782d7", "usability.js blob");
const { shopPurposeOptions } = require(uxPath);
const stem7 = w => { let x = w; if (x.length > 4 && x.endsWith("eed")) return x.slice(0, -1); if (x.length > 5 && x.endsWith("ing")) x = x.slice(0, -3); else if (x.length > 4 && x.endsWith("ed")) x = x.slice(0, -2); else if (x.length > 4 && x.endsWith("es")) x = x.slice(0, -2); else if (x.length > 3 && x.endsWith("s")) x = x.slice(0, -1); if (x !== w && x.length > 3 && x.at(-1) === x.at(-2) && !"aeiou".includes(x.at(-1))) x = x.slice(0, -1); return x };
const terms7 = t => norm(t).split(" ").filter(w => w && !STOP.has(w)).map(stem7);
const SELF = new Set(["my", "me", "i", "myself", "team", "teammate", "teammates", "ally", "allies", "self", "own"]), ENEMY = new Set(["they", "their", "them", "enemy", "enemies", "against", "stop", "counter"]);
const PURPOSES = shopPurposeOptions.filter(([id]) => id).map(([id, label, re]) => ({ words: new Set(terms7(label + " " + re.source.replace(/\\b|\(\?[:!]|[()|?*.\\]/g, " "))), re }));
const items7 = itemRecs.map(x => { const it = items.find(i => i.id === x.r.id); return { r: x.r, raw: it, tags: new Set(terms7(it.tags)), effect: new Set(terms7(it.effect)) } });
const THREATS7 = THREATS.map(t => ({ ...t, words: new Set([...t.words].flatMap(w => [w, stem7(w)])) }));
function purpose7(q) {
  const raw = norm(q).split(" "), qt = [...new Set(terms7(q))]; if (!qt.length) return [];
  const selfOnly = raw.some(w => SELF.has(w)) && !raw.some(w => ENEMY.has(w));
  return items7.map(x => {
    if (selfOnly && /\banti heal\b/i.test(x.raw.tags)) return { r: x.r, s: 0 };
    let s = 0; for (const t of qt) { if (x.tags.has(t)) s += 2; if (x.effect.has(t)) s += 1 }
    for (const p of PURPOSES) if (p.re.test(x.raw.tags)) s += 2 * qt.filter(t => p.words.has(t)).length;
    if (!selfOnly) for (const th of THREATS7) if (th.items.includes(x.r.name)) s += 3 * qt.filter(t => th.words.has(t)).length;
    return { r: x.r, s } }).filter(x => x.s >= 2).sort((a, b) => b.s - a.s || a.r.key - b.r.key).slice(0, 3).map(x => x.r);
}
const exactName = q => { const n = norm(q); return n ? records.find(r => norm(r.name) === n) : null };
const designs = {
  incumbent: (q, inc) => inc,
  C1_best_match: (q, inc) => [...bestMatch(q), ...inc],
  C2_best_match_plus_typo: (q, inc) => { const b = bestMatch(q); if (inc.length || b.length) return [...b, ...inc]; const n = norm(q); return n.length < 5 ? [] : top(records.filter(r => oneEdit(n, norm(r.name))), 5) },
  C5_posthoc_C2_plus_anyterm: (q, inc) => { const c2 = designs.C2_best_match_plus_typo(q, inc); return c2.length ? c2 : top(anyTerm(q), 5) },
  C6_prereg_C2_plus_purpose: (q, inc) => { const c2 = designs.C2_best_match_plus_typo(q, inc); const pr = top(purpose(q), 3); const seen = new Set(pr.map(KEY)); return [...pr, ...c2.filter(v => !seen.has(KEY(v)))] },
  C7_prereg_purpose_fixed: (q, inc) => { const c2 = designs.C2_best_match_plus_typo(q, inc); const ex = exactName(q); const pr = top(purpose7(q), 3).filter(v => !ex || KEY(v) !== KEY(ex)); const seen = new Set(pr.map(KEY)); const rest = c2.filter(v => !seen.has(KEY(v))); return ex ? [rest[0], ...pr, ...rest.slice(1)] : [...pr, ...rest] },
  C3_minisearch_top_plus_fallback: (q, inc) => { if (!norm(q)) return []; const res = ms.search(q, msOpts).map(h => records[h.id]); return inc.length ? [...top(res, 1), ...inc] : top(res, 5) },
  C4_fuse_top_plus_fallback: (q, inc) => { if (!norm(q)) return []; const res = fuse.search(q).map(h => h.item); return inc.length ? [...top(res, 1), ...inc] : top(res, 5) },
};
const out = { incumbent_file_sha256: ui.incumbent_file_sha256, chrome: ui.chrome, libs: { minisearch: require(path.join(libs, "node_modules/minisearch/package.json")).version, fuse: require(path.join(libs, "node_modules/fuse.js/package.json")).version }, summary: {}, rows: [] };
for (const [name, fn] of Object.entries(designs)) {
  const S = {}; const add = (c, k, v) => { S[c] ??= { n: 0, found: 0, pos1: 0, keysSum: 0, falseRows: 0, acceptableOnly: 0 }; S[c][k] += v };
  queries.forEach((qq, i) => {
    const inc = strip(ui.rows[i].visible); const shown = fn(qq.q, inc).filter(v => ["hero", "item", "ability"].includes(v.group) || true);
    const tgt = new Set(qq.targets.map(KEY)), acc = new Set(qq.acceptable.map(KEY));
    const pos = shown.findIndex(v => tgt.has(KEY(v))) + 1;
    const core = shown.filter(v => ["hero", "item", "ability"].includes(v.group));
    const c = qq.category; add(c, "n", 1);
    if (tgt.size) { add(c, "found", pos > 0 ? 1 : 0); add(c, "pos1", pos === 1 ? 1 : 0); add(c, "keysSum", pos > 0 ? pos : 0); if (!pos && shown.some(v => acc.has(KEY(v)))) add(c, "acceptableOnly", 1) }
    else add(c, "falseRows", core.filter(v => !acc.has(KEY(v))).length ? 1 : 0);
    out.rows.push({ design: name, q: qq.q, category: c, pos, shown: shown.slice(0, 8).map(v => v.group[0] + ":" + v.name) });
  });
  const T = { n: 0, found: 0, pos1: 0, keysSum: 0, scored: 0, negN: 0, negFalse: 0 };
  for (const [c, s] of Object.entries(S)) { if (c === "negative" || c === "intent-unsupported") { T.negN += s.n; T.negFalse += s.falseRows } else { T.scored += s.n; T.found += s.found; T.pos1 += s.pos1; T.keysSum += s.keysSum } }
  T.meanArrowPressesWhenFound = +(T.keysSum / Math.max(1, T.found)).toFixed(2);
  out.summary[name] = { total: T, byCategory: S };
}
console.log(JSON.stringify(out, null, 1));
