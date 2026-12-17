import {mkdirSync,openSync,writeSync,closeSync,writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {Parser,ParserConfiguration,InterceptorStage,MessagePacketType} from '@deademx/deadlock';
const out=process.argv[2]; if(!out)throw Error('Usage: zstd -dc match.dem.zst | node extract-events.mjs OUTPUT_DIR');
mkdirSync(out,{recursive:true});
const suffixes=['DAMAGE','MAP_PING','TEAM_REWARDS','ABILITY_CHANGED','RECENT_DAMAGE_SUMMARY','GOLD_HISTORY','ABILITY_INTERRUPTED','HERO_KILLED','RETURN_IDOL','MAP_LINE','BULLET_HIT','OBJECTIVE_MASK','MODIFIER_APPLIED','AURA_MODIFIER_APPLIED','OBSTRUCTED_SHOT_FIRED','ABILITY_LATE_FAILURE','ABILITY_PING','STAMINA_CONSUMED','ABILITY_NOTIFY','CURRENCY_CHANGED','GAME_OVER','BOSS_KILLED','BOSS_DAMAGED','MID_BOSS_SPAWNED','REJUV_STATUS','KILL_STREAK','PLAYER_RESPAWNED','MELEE_HIT','FLEX_SLOT_UNLOCKED','SEASONAL_KILL','ITEM_PURCHASE_NOTIFICATION','ENTITY_PORTALLED','STREET_BRAWL_SCORING','IMPORTANT_ABILITY_USED','BANNED_HEROES','COMBAT_LOG_ENTRY','COMBAT_LOG_BULK_DATA','SOUL_BAG_PICKUP','ITEM_ACQUIRED'];
const types=suffixes.map(s=>[s,MessagePacketType['CITADEL_USER_MESSAGE_'+s]]).filter(([,v])=>v);
const byCode=new Map(types.map(([s,t])=>[t.code,s]));const counts=Object.fromEntries(types.map(([s])=>[s,0]));const fds=new Map();
const parser=new Parser(new ParserConfiguration({messagePacketTypes:types.map(([,t])=>t)}));
let error=null;
parser.registerPostInterceptor(InterceptorStage.MESSAGE_PACKET,(demo,packet)=>{
 const name=byCode.get(packet.type.code);if(!name)return;
 if(!fds.has(name))fds.set(name,openSync(join(out,name.toLowerCase()+'.ndjson'),'wx'));
 const row=JSON.stringify({tick:demo.tick,type:name,data:packet.data},(_,v)=>typeof v==='bigint'?v.toString():v);
 writeSync(fds.get(name),row+'\n');counts[name]++;
});
try{await parser.parse(process.stdin);}catch(e){error=String(e);process.exitCode=1;}finally{for(const fd of fds.values())closeSync(fd);await parser.dispose();writeFileSync(join(out,'extraction.json'),JSON.stringify({complete:error===null,error,counts,parser:'@deademx/deadlock@5.3.0',time_basis:'raw demo tick; not match seconds; bigint values are decimal strings',excluded:'chat, player names, typing, voice and non-gameplay packets; full originals retained separately'},null,2)+'\n');}
