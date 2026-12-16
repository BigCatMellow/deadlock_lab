// The build-time threat rule must give exactly what the incumbent's own heroThreats() gives.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { join } from 'node:path';
import { openKnowledge } from '../src/lib/db.js';
const incumbent = process.env.INCUMBENT || new URL('../../../bigcatmellow/deadlock/', import.meta.url).pathname; // companion checkout at the pinned revision
const require = createRequire(import.meta.url);
test('hero_threat matches heroThreats()', async () => {
  const k = await openKnowledge(readFileSync(new URL('../public/knowledge.sqlite', import.meta.url)));
  const { heroThreats } = require(join(incumbent, 'src/features/threat-answer.js'));
  const heroes = require(join(incumbent, 'src/data/heroes.json'));
  const js = heroes.flatMap(h => heroThreats(h).map(t => h.id + ':' + t)).sort();
  const db = k.rows("SELECT hero_id || ':' || threat_id p FROM hero_threat").map(r => r.p).sort();
  assert.deepEqual(db, js);
});
