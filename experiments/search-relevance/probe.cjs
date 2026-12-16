// Read-only reduced corpus probe. No production search execution or asset imports.
const fs = require("node:fs");
const crypto = require("node:crypto");
const path = require("node:path");
const assert = require("node:assert/strict");
const pinned = {"revision":"ae48aa488d6f88175b0580865e0a3bd2bbc330e5","heroes":"59350f1fa400a6db2f7999ee7b716fa05f372b1e","items":"e5801ea5e0dfd9f823e473765754a9f7d19bec20"};
function readPinned(root,file,sha){
 const data=fs.readFileSync(path.join(root,"src/data",file));
 const actual=crypto.createHash("sha1").update("blob "+data.length+"\0").update(data).digest("hex");
 assert.equal(actual,sha,"Wrong fixture blob: "+file);
 return JSON.parse(data);
}
function norm(v){return String(v??"").toLowerCase().normalize("NFKD").replace(/[^a-z0-9]+/g," ").trim()}
function corpus(heroes,items){const cats={Orange:"Weapon",Green:"Vitality",Purple:"Spirit"};return [...heroes.map(h=>({group:"hero",id:h.id,name:h.name,text:[h.name,h.weapon,h.weaponClass,h.role,h.loop,h.counter,h.tags.join(" "),h.abilities.map(a=>a.name+" "+a.effect).join(" "),h.stages.flatMap(s=>s.items).join(" "),h.burst?"burst rifle":""].join(" ")})),...items.map(i=>({group:"item",id:i.id,name:i.name,text:[i.name,i.tags,i.effect,i.color,cats[i.color]].join(" ")})),...heroes.flatMap(h=>h.abilities.map(a=>({group:"ability",id:h.id+"/"+a.id,name:a.name,text:a.name+" "+a.effect})))]}
function baseline(records,q){const terms=norm(q).split(" ").filter(Boolean);if(!terms.length)return [];return records.filter(r=>terms.every(t=>norm(r.text).includes(t)))}
function oneEdit(a,b){if(a===b)return true;if(Math.abs(a.length-b.length)>1)return false;if(a.length===b.length){const diff=[];for(let k=0;k<a.length;k++)if(a[k]!==b[k])diff.push(k);return diff.length===1||(diff.length===2&&diff[1]===diff[0]+1&&a[diff[0]]===b[diff[1]]&&a[diff[1]]===b[diff[0]])}if(a.length>b.length)[a,b]=[b,a];let j=0;while(j<a.length&&a[j]===b[j])j++;return a.slice(j)===b.slice(j+1)}
function candidate(records,q){const n=norm(q);if(!n)return [];const literal=baseline(records,q);if(literal.length){const weight=r=>norm(r.name)===n?2:norm(r.name).startsWith(n)?1:0;return literal.map((r,i)=>({r,i})).sort((a,b)=>weight(b.r)-weight(a.r)||a.i-b.i).map(x=>x.r)}if(n.length<5)return [];return records.filter(r=>oneEdit(n,norm(r.name))).map(r=>({...r,suggestion:true}))}
function evaluate(records,cases){return cases.map(([q,group,id])=>{const b=baseline(records,q),c=candidate(records,q);const rank=(rs)=>id===null?(rs.length===0?0:-1):rs.filter(r=>r.group===group).findIndex(r=>r.id===id)+1;return {query:q,group,id,baseline:rank(b),candidate:rank(c),baselineHits:b.length,candidateHits:c.length,suggestion:c.some(r=>r.id===id&&r.suggestion===true)}})}
const cases=[
  [
    "Paradox",
    "hero",
    "paradox"
  ],
  [
    "Wraith",
    "hero",
    "wraith"
  ],
  [
    "Healbane",
    "item",
    "healbane"
  ],
  [
    "Active Reload",
    "item",
    "active-reload"
  ],
  [
    "Extra Stamina",
    "item",
    "extra-stamina"
  ],
  [
    "Silence Wave",
    "item",
    "silence-wave"
  ],
  [
    "Time Wall",
    "ability",
    "paradox/time-wall"
  ],
  [
    "Sleep Dagger",
    "ability",
    "haze/sleep-dagger"
  ],
  [
    "Paradx",
    "hero",
    "paradox"
  ],
  [
    "Wriath",
    "hero",
    "wraith"
  ],
  [
    "Healbnae",
    "item",
    "healbane"
  ],
  [
    "Active Relod",
    "item",
    "active-reload"
  ],
  [
    "Time Wal",
    "ability",
    "paradox/time-wall"
  ],
  [
    "Sleep Daggr",
    "ability",
    "haze/sleep-dagger"
  ],
  [
    "zzqxx",
    null,
    null
  ],
  [
    "",
    null,
    null
  ],
  [
    "xy",
    null,
    null
  ]
];
if(require.main===module){
 const root=process.argv[2];
 if(!root)throw Error("Usage: node probe.cjs <pinned companion checkout>");
 const records=corpus(readPinned(root,"heroes.json",pinned.heroes),readPinned(root,"items.json",pinned.items));
 console.log(JSON.stringify(evaluate(records,cases),null,2));
}
module.exports={norm,corpus,baseline,oneEdit,candidate,evaluate,cases};
