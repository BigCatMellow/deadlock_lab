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
for (const [name, fn] of Object.entries(q)) {
  test(`query ${name} runs and returns data`, () => {
    const out = (fn as (...a: unknown[]) => unknown)(...(args[name] ?? []));
    assert.ok(Array.isArray(out) ? out.length > 0 : out !== null, `${name} returned nothing`);
  });
}
test('every query is exercised', () => assert.deepEqual(Object.keys(q).filter(n => !(n in args) && q[n as keyof typeof q].length > 0), []));
