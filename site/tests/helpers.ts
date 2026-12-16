import { readFileSync } from 'node:fs';
import { openKnowledge } from '../src/lib/db.ts';
import { queries } from '../src/lib/queries.ts';
export const k = await openKnowledge(readFileSync(new URL('../public/knowledge.sqlite', import.meta.url)));
export const q = queries(k);
