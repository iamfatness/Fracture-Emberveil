'use strict'
// Replay archived references with a passive observer. Never load player traces.
const {game,jobs}=require('./run.cjs')
const {heroes,comps}=require('../../Web/world')
const assert=require('node:assert/strict')
const fs=require('node:fs'),path=require('node:path'),readline=require('node:readline')
function observer(team){
 let at,score,dead=new Set()
 const out={first:[],next:[],gain:[0,0],ticks:0}
 return {out,observe(w){
  if(at!==undefined&&out.ticks===300)return
  const falls=w.players.filter(p=>p.dead&&!dead.has(p.uid))
  if(!falls.length&&at===undefined)return
  if(at===undefined){at=w.tick;score=w.score.slice()}
  out.ticks=w.tick-at
  for(const p of falls){
   const position=p.recap.position
   out[out.ticks?'next':'first'].push({tick:out.ticks,ours:p.team===team,hero:heroes[p.h][0],
    killer:heroes[p.recap.killer][0],...position})
  }
  dead=new Set(w.players.filter(p=>p.dead).map(p=>p.uid))
  for(let t=0;t<=1;t++)out.gain[t]=w.score[t^team]-score[t^team]
 }}
}
function increment(obj,key){obj[key]=(obj[key]||0)+1}
function collect(result,event,won){
 const {first,next,gain,ticks}=event
 assert.equal(ticks,300)
 const mine=next.filter(p=>p.ours)
 increment(result,'games')
 if(won)increment(result,'wins')
 if(gain[0]>gain[1]+1e-6)increment(result,'aheadOnGain')
 else if(gain[1]>gain[0]+1e-6)increment(result,'behindOnGain')
 else increment(result,'levelOnGain')
 if(next.length){
  const fallen=next.filter(p=>p.tick===next[0].tick)
  increment(result,fallen.some(p=>p.ours)&&fallen.some(p=>!p.ours)?'tradeNext':next[0].ours?'lostNext':'scoredNext')
 }else increment(result,'quiet')
 for(const p of first)increment(result,'firstFall_'+p.hero)
 for(const p of mine){
  increment(result,'loss_'+p.hero)
  increment(result,'killer_'+p.killer)
  increment(result,'lane_'+p.lane)
  increment(result,p.onPoint?'inside':'outside')
 }
 if(mine.length){
  increment(result,'lostSomeone')
  if(mine[0].tick<=60)increment(result,'lostWithinSecond')
 }
}
async function run(root,split){
 const seedCount={train:60,reserve:12}[split]
 const wanted=jobs(seedCount,'pilot',split,31000000).filter(j=>!j.map&&(j.a===1||j.b===1))
 const key=(seed,a,b,side)=>[seed,a,b,side].join('/')
 const archived=new Map()
 for await(const line of readline.createInterface({input:fs.createReadStream(path.join(root,split+'.jsonl'))})){
  const r=JSON.parse(line)
  if(r.variant!=='reference'||r.map!=='Basalt'||![r.a,r.b].includes('Brawl'))continue
  const k=key(r.seed,r.a,r.b,r.side)
  assert.ok(!archived.has(k))
  archived.set(k,r)
 }
 assert.equal(archived.size,wanted.length*2)
 const summary={}
 for(const j of wanted)for(const side of [0,1]){
  const team=j.a===1?side:1-side,opponent=comps[j.a===1?j.b:j.a]
  const {observe,out}=observer(team)
  const row=game({...j,observe,crossing:null},side),k=key(row.seed,row.a,row.b,row.side)
  const old=archived.get(k)
  assert.ok(old)
  assert.deepEqual({...row,revision:old.revision},old)
  archived.delete(k)
  const group=opponent+(row.first==='trade'?'Trade':row.first===team?'Lead':'Behind')
  collect(summary[group]??={},out,row.winner===team)
 }
 assert.equal(archived.size,0)
 console.log(JSON.stringify(summary,null,2))
}
if(require.main===module)run(process.argv[2],process.argv[3]).catch(e=>{console.error(e);process.exitCode=1})
module.exports={observer,collect}
