// The build-time threat rule must give exactly what the incumbent's own heroThreats() gives.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { join } from 'node:path';
import { q } from './helpers.ts';
const incumbent = process.env.INCUMBENT || new URL('../../../bigcatmellow/deadlock/', import.meta.url).pathname; // companion checkout at the pinned revision
const require = createRequire(import.meta.url);
test('hero_threat matches heroThreats()', () => {
  const { heroThreats } = require(join(incumbent, 'src/features/threat-answer.js'));
  const heroes: { id: string }[] = require(join(incumbent, 'src/data/heroes.json'));
  const js = heroes.flatMap(h => (heroThreats(h) as string[]).map(t => h.id + ':' + t)).sort();
  assert.deepEqual(q.heroThreatPairs().sort(), js);
});
