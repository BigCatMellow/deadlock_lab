// Every SQL statement the site runs, in one place, with the row type it returns.
// tests/queries.test.ts runs each one against the real database, so a wrong table or column fails the tests.
import type { Knowledge } from './db.ts';
import type { AbilityRow, HeroRow, ItemRow, ThreatRow } from './schema.ts';

export type Kind = 'hero' | 'item' | 'ability';
export interface NameRow { kind: Kind; ref: string; name: string; detail: string }
export interface StageItem { stage: number; label: string; id: string; name: string; category: ItemRow['category'] }
export interface Answer { id: string; name: string; effect: string; category: string }
export interface TeamThreat extends Pick<ThreatRow, 'id' | 'name' | 'why'> { n: number }

export function queries(k: Knowledge) {
  return {
    names: (): NameRow[] => [
      ...k.rows<NameRow>("SELECT 'hero' kind, id ref, name, role detail FROM hero ORDER BY name"),
      ...k.rows<NameRow>("SELECT 'item' kind, id ref, name, effect detail FROM item ORDER BY name"),
      ...k.rows<NameRow>("SELECT 'ability' kind, a.id ref, a.name, h.name || ' — ' || a.effect detail FROM ability a JOIN hero h ON h.id = a.hero_id ORDER BY a.name"),
    ],
    itemsForNeeds: () => k.rows<Pick<ItemRow, 'id' | 'name' | 'tags' | 'effect'>>('SELECT id, name, tags, effect FROM item'),
    purposes: () => k.rows<{ id: string; label: string; pattern: string }>('SELECT id, label, pattern FROM purpose'),
    purposeItems: (purposeId: string) => k.rows<{ item_id: string }>('SELECT item_id FROM item_purpose WHERE purpose_id = ?', [purposeId]).map(r => r.item_id),
    threats: () => k.rows<Pick<ThreatRow, 'id' | 'name' | 'why'>>('SELECT id, name, why FROM threat ORDER BY ord'),
    threatItems: (threatId: string) => k.rows<{ item_id: string }>('SELECT item_id FROM threat_answer WHERE threat_id = ? ORDER BY pos', [threatId]).map(r => r.item_id),
    fts: (match: string) => k.rows<{ kind: Kind; ref: string; score: number }>('SELECT kind, ref, bm25(search, 0, 0, 10, 1) score FROM search WHERE search MATCH ? ORDER BY score LIMIT 30', [match]),
    heroList: () => k.rows<Pick<HeroRow, 'id' | 'name' | 'role'>>('SELECT id, name, role FROM hero ORDER BY name'),
    itemsByCategory: (category: string) => k.rows<Pick<ItemRow, 'id' | 'name' | 'tier'>>('SELECT id, name, tier FROM item WHERE category = ? ORDER BY tier, name', [category]),
    hero: (id: string) => k.one<HeroRow>('SELECT * FROM hero WHERE id = ?', [id]),
    abilities: (heroId: string) => k.rows<AbilityRow>('SELECT * FROM ability WHERE hero_id = ? ORDER BY slot', [heroId]),
    build: (heroId: string) => k.rows<StageItem>('SELECT b.stage, b.label, i.id, i.name, i.category FROM build_stage b JOIN item i ON i.id = b.item_id WHERE b.hero_id = ? ORDER BY b.stage, b.pos', [heroId]),
    heroClaims: (heroId: string) => k.rows<{ field: string; text: string; kind: string }>("SELECT field, text, kind FROM claim WHERE subject_kind = 'hero' AND subject_id = ?", [heroId]),
    heroThreats: (heroId: string) => k.rows<Pick<ThreatRow, 'name' | 'why'>>('SELECT t.name, t.why FROM hero_threat ht JOIN threat t ON t.id = ht.threat_id WHERE ht.hero_id = ? ORDER BY t.ord', [heroId]),
    item: (id: string) => k.one<ItemRow>('SELECT * FROM item WHERE id = ?', [id]),
    itemPurposes: (itemId: string) => k.rows<{ label: string }>('SELECT p.label FROM item_purpose ip JOIN purpose p ON p.id = ip.purpose_id WHERE ip.item_id = ?', [itemId]),
    itemAnswers: (itemId: string) => k.rows<Pick<ThreatRow, 'name' | 'why'>>('SELECT t.name, t.why FROM threat_answer a JOIN threat t ON t.id = a.threat_id WHERE a.item_id = ? ORDER BY t.ord', [itemId]),
    itemBuilds: (itemId: string) => k.rows<{ id: string; name: string; label: string }>('SELECT DISTINCT h.id, h.name, b.label FROM build_stage b JOIN hero h ON h.id = b.hero_id WHERE b.item_id = ? ORDER BY b.stage, h.name', [itemId]),
    teamThreats: (team: string[]) => team.length ? k.rows<TeamThreat>(`SELECT t.id, t.name, t.why, count(*) n FROM hero_threat ht JOIN threat t ON t.id = ht.threat_id
        WHERE ht.hero_id IN (${team.map(() => '?').join(',')}) GROUP BY t.id ORDER BY n DESC, t.ord`, team) : [],
    firstAnswer: (threatId: string) => k.one<Answer>('SELECT i.id, i.name, i.effect, i.category FROM threat_answer a JOIN item i ON i.id = a.item_id WHERE a.threat_id = ? ORDER BY a.pos', [threatId]),
    heroThreatPairs: () => k.rows<{ p: string }>("SELECT hero_id || ':' || threat_id p FROM hero_threat").map(r => r.p),
  };
}
export type Queries = ReturnType<typeof queries>;
