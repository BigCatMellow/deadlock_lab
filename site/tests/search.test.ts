import { test } from 'node:test';
import assert from 'node:assert/strict';
import { q } from './helpers.ts';
import { createSearch, oneEdit, stem } from '../src/lib/search.ts';
const search = createSearch(q);
const first = (s: string) => { const r = search(s).rows[0]; return r && r.kind + ':' + r.name };
test('exact names come first, items included', () => {
  assert.equal(first('Healbane'), 'item:Healbane');
  assert.equal(first('extra stamina'), 'item:Extra Stamina');
  assert.equal(first('Wraith'), 'hero:Wraith');
  assert.equal(first('Spirit Snare'), 'ability:Spirit Snare');
});
test('typos get one-edit suggestions only when nothing matches', () => {
  assert.ok(search('healbaine').suggestions.some(r => r.name === 'Healbane'));
  assert.ok(search('warpstone').suggestions.some(r => r.name === 'Warp Stone'));
  assert.deepEqual(search('qwzxv').rows, []);
});
test('needs map to items, with polarity', () => {
  assert.ok(search('stop their healing').needs.some(r => r.name === 'Healbane'));
  assert.ok(!search('heal my team').needs.some(r => r.name === 'Healbane'));
});
test('helpers', () => { assert.equal(stem('stunned'), 'stun'); assert.equal(stem('meleed'), 'melee'); assert.ok(oneEdit('wriath', 'wraith')) });
test('edge cases: FTS syntax, long and non-Latin input', () => {
  for (const s of ['"', '*', 'NEAR(a b)', 'a - b', 'x'.repeat(10000), 'ハンター', '   ']) assert.doesNotThrow(() => search(s));
  assert.ok(Array.isArray(search('word '.repeat(50)).rows));
});
