// Runs every query in src/lib/queries.ts against the real database with real arguments.
// SQL is a string to TypeScript, so a wrong table or column only shows up when the statement runs: here.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { q } from './helpers.ts';
const args: Record<string, unknown[]> = {
  purposeItems: ['antiheal'], threatItems: ['heal'], fts: ['"heal"*'], itemsByCategory: ['Spirit'], hero: ['wraith'], abilities: ['wraith'],
  build: ['wraith'], heroClaims: ['wraith'], heroThreats: ['dynamo'], item: ['healbane'], itemPurposes: ['healbane'], itemAnswers: ['healbane'],
  itemBuilds: ['extra-health'], teamThreats: [['seven', 'dynamo']], firstAnswer: ['heal'],
};
// The columns each query must return. The row types in queries.ts are casts, so this is what holds them to the SQL.
const keys: Record<string, string[]> = {
  names: ['kind', 'ref', 'name', 'detail'], itemsForNeeds: ['id', 'name', 'tags', 'effect'], purposes: ['id', 'label', 'pattern'], threats: ['id', 'name', 'why'],
  fts: ['kind', 'ref', 'score'], heroList: ['id', 'name', 'role'], itemsByCategory: ['id', 'name', 'tier'],
  hero: ['id', 'name', 'role', 'weapon', 'weapon_class', 'mag', 'mix_weapon', 'mix_vitality', 'mix_spirit', 'tags', 'url'],
  abilities: ['id', 'hero_id', 'slot', 'name', 'effect'], build: ['stage', 'label', 'id', 'name', 'category'], heroClaims: ['field', 'text', 'kind'],
  heroThreats: ['name', 'why'], item: ['id', 'name', 'category', 'tier', 'tags', 'effect', 'url', 'limited'], itemPurposes: ['label'], itemAnswers: ['name', 'why'],
  itemBuilds: ['id', 'name', 'label'], teamThreats: ['id', 'name', 'why', 'n'], firstAnswer: ['id', 'name', 'effect', 'category'],
};
for (const [name, fn] of Object.entries(q)) {
  test(`query ${name} runs, returns data, and has the declared columns`, () => {
    const out = (fn as (...a: unknown[]) => unknown)(...(args[name] ?? []));
    assert.ok(Array.isArray(out) ? out.length > 0 : out !== null, `${name} returned nothing`);
    const row = Array.isArray(out) ? out[0] : out;
    if (keys[name] && row && typeof row === 'object') assert.deepEqual(Object.keys(row).sort(), [...keys[name]!].sort(), `${name} columns`);
  });
}
test('every query is exercised', () => assert.deepEqual(Object.keys(q).filter(n => !(n in args) && q[n as keyof typeof q].length > 0), []));
