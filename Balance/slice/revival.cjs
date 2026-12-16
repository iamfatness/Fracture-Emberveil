'use strict'
const {Worker,isMainThread,parentPort,workerData}=require('node:worker_threads')
const assert=require('node:assert/strict')
const fs=require('node:fs')
const {match,step,decide,ray,heroes,stageReturn}=require('../../Web/world')
function round(plan,seed,mode){
 const w=match(5,false,plan)
 const stage=mode==='open'?()=>{}:mode==='sheltered'?undefined:p=>{
  if(mode==='split')stageReturn(p,3.25)
  else {
   stageReturn(p)
   const sign=p.team?-1:1
   p.y=sign*[3.65,-3.65,3.65,-5.1,5.1][p.slot]
   p.x=-sign*(p.slot?13.4:14.85)
  }
 }
 for(const p of w.players)p.human=true
 const life=w.players.map(()=>({}))
 const result={plan,seed,mode,revived:0,covered:0,early:0,visible:0,camped:0,failed:0,arrivals:[],recovery:[],breaks:0,stuck:0}
 const broken=[null,null]
 let orders
 while(w.tick<60*720&&w.win<0){
  if(w.tick%6===0){
   orders=decide(w,plan,seed,w.tick/6,ray,heroes)
  }
  step(w,orders,1/60,stage)
  const dead=[0,0]
  for(const p of w.players){
   let l=life[p.uid]
   if(l.start&&!l.dead&&p.hurt>l.hurt&&w.tick-l.start<=60&&!l.early){l.early=true;result.early++}
   if(p.dead){
    if(!l.dead&&l.start&&!l.arrived){
     result.failed++
     if(w.tick-l.start<120)result.camped++
    }
    l.dead=true;dead[p.team]++
   }else if(l.dead){
    const foes=w.players.filter(q=>q.team!==p.team&&!q.dead)
    const exposed=q=>ray(p.x,p.y,q.x-p.x,q.y-p.y)>=1&&Math.hypot(p.x-q.x,p.y-q.y)<=heroes[q.h][8]
    if(p.pier)result.covered++
    result.visible+=+foes.some(exposed)
    result.revived++
    life[p.uid]={start:w.tick,hurt:p.hurt}
   }else if(l.start){
    const elapsed=w.tick-l.start
    if(!l.arrived&&Math.hypot(p.x,p.y)<w.radius){result.arrivals.push(elapsed);l.arrived=true}
    if(elapsed===300&&Math.abs(p.x)>12.58&&!l.arrived)result.stuck++
   }
  }
  for(let t=0;t<2;t++){
   if(dead[t]>=3&&!broken[t]){broken[t]=w.tick;result.breaks++}
   if(broken[t]&&w.count[t]>=3){result.recovery.push(w.tick-broken[t]);broken[t]=null}
  }
 }
 return {...result,win:w.win,duration:w.tick}
}
if(!isMainThread){
 for(const job of workerData)parentPort.postMessage(round(...job))
}else{
 const modes=process.argv[4]?process.argv[4].split(","):["open","sheltered"]
 assert.ok(modes.every(m=>["open","sheltered","near","split"].includes(m)))
 const jobs=[],n=Number(process.argv[2]||12),start=Number(process.argv[3]||8300001)
 for(let i=0;i<n;i++)for(const [a,b] of [[0,1],[1,2],[2,0]])for(const plans of [[a,b],[b,a]])
  for(const mode of modes)jobs.push([plans,start+i*37,mode])
 const rows=[]
 const total=(group,k)=>group.reduce((s,r)=>s+r[k],0)
 const mean=values=>+(values.reduce((a,b)=>a+b,0)/values.length/60).toFixed(3)
 const summary={}
 Promise.all(Array.from({length:5},(_,i)=>new Promise((resolve,reject)=>{
  const worker=new Worker(__filename,{workerData:jobs.filter((_,j)=>j%5===i)})
  worker.on('message',r=>rows.push(r));worker.on('error',reject);worker.on('exit',c=>c?reject(Error(c)):resolve())
 }))).then(()=>{
  assert.equal(rows.length,jobs.length)
  for(const mode of modes){
   const group=rows.filter(r=>r.mode===mode)
   const stats={games:group.length,seconds:mean(group.map(r=>r.duration)),west:group.filter(r=>r.win===0).length,
    wins:[0,1,2].map(t=>group.filter(r=>r.plan[r.win]===t).length),timeout:group.filter(r=>r.win<0).length}
   for(const k of ['revived','covered','visible','early','camped','failed','stuck','breaks'])stats[k]=total(group,k)
   for(const k of ['arrivals','recovery']){
    const values=group.flatMap(r=>r[k]).sort((a,b)=>a-b)
    stats[k]={n:values.length,mean:mean(values),p90:values[Math.floor(.9*values.length)]/60}
   }
   summary[mode]=stats
  }
  console.log(JSON.stringify(summary,null,2))
  fs.writeFileSync('output/revival-'+start+'.json',JSON.stringify({summary,rows}),{flag:'wx'})
 })
}
