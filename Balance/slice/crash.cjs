'use strict'
// Basalt 5v5 Korr crash experiment. Each paired trial uses the same controller
// on the other nine slots. Compute outcomes on the step after collision resolution.
const {Worker,isMainThread,parentPort,workerData}=require('node:worker_threads')
const {crashWindow,match,step,decide,heroes,comps,ray}=require('../../Web/world')
const assert=require('node:assert/strict')
const distance=(p,q)=>Math.hypot(p.x-q.x,p.y-q.y)
function play({a,b,side,seed,policy}){
 const plans=side?[b,a]:[a,b],w=match(5,false,plans),p=w.players[side]
 p.h=3;p.hp=heroes[3][4]
 for(const q of w.players)q.human=true
 let orders,last=null
 const result={plan:comps[a],policy,won:0,deaths:0,casts:0,hits:0,behind:0,noSupport:0,out:0,early:0,censored:0}
 const gate=(world,q,a,style,ray)=>policy!=='candidate'||q!==p||crashWindow(world,q,a,style,ray)
 while(w.tick<60*720&&w.win<0){
  if(w.tick%6===0){
   orders=decide(w,plans,seed,w.tick/6,ray,heroes,1,gate)
   const cmd=orders[side]
   if(cmd?.skill){
    const u=Math.cos(cmd.a),v=Math.sin(cmd.a)
    const end={x:p.x+4.5*u,y:p.y+4.5*v}
    const front=w.players.some(q=>q.team!==side&&!q.dead&&distance(q,end)<3&&(q.x-end.x)*u+(q.y-end.y)*v>1)
    if(policy==='front')cmd.skill=front
    if(policy==='rim')cmd.skill=front&&Math.hypot(end.x,end.y)<=w.radius
    if(policy==='approach')cmd.skill=front&&Math.hypot(p.x,p.y)>w.radius
    if(policy==='entry')cmd.skill=front&&Math.hypot(p.x,p.y)>w.radius&&Math.hypot(end.x,end.y)<=w.radius&&ray(p.x,p.y,u,v)>4.5
    if(policy==='hold')cmd.skill=false
   }
  }
  const cd=p.cd,alive=!p.dead
  step(w,orders,1/60)
  if(p.cd>cd&&alive){
   result.casts++
   const visible=q=>!q.dead&&ray(p.x,p.y,q.x-p.x,q.y-p.y)>=1
   const close=w.players.filter(q=>q.team!==side&&visible(q)&&distance(p,q)<3)
   if(close.length)result.hits++
   if(close.length&&!close.some(q=>(q.x-p.x)*Math.cos(p.a)+(q.y-p.y)*Math.sin(p.a)>0))result.behind++
   if(!w.players.some(q=>q.team===side&&q.h%3===2&&visible(q)&&distance(p,q)<=heroes[q.h][8]))result.noSupport++
   if(Math.hypot(p.x,p.y)>w.radius)result.out++
   last=w.tick
  }
  if(last!==null&&w.tick-last>=120)last=null
  if(alive&&p.dead){
   result.deaths++
   if(last!==null)result.early++
   last=null
  }
 }
 assert.ok(w.win>=0)
 result.won=+(w.win===side);result.censored=+(last!==null)
 return result
}
if(!isMainThread){
 for(const job of workerData)parentPort.postMessage(job.policies.map(policy=>play({...job,policy})))
}else{
 const n=Number(process.argv[2]||12),seed0=Number(process.argv[3]||20000001)
 const policies=(process.argv[4]||'default,hold,front,rim,approach').split(',')
 assert.ok(Number.isSafeInteger(n)&&n>0&&Number.isSafeInteger(seed0)&&policies[0]==='default')
 assert.ok(policies.every(p=>['default','hold','front','rim','approach','entry','candidate'].includes(p)))
 const jobs=[],rows=[]
 for(let i=0;i<n;i++)for(const a of [0,1,2])for(const b of [0,1,2])if(a!==b)
  for(const side of [0,1])jobs.push({a,b,side,seed:seed0+37*i,policies})
 Promise.all(Array.from({length:5},(_,i)=>new Promise((resolve,reject)=>{
  const w=new Worker(__filename,{workerData:jobs.filter((_,j)=>j%5===i)})
  w.on('message',r=>rows.push(r))
  w.on('error',reject)
  w.on('exit',code=>code?reject(Error(String(code))):resolve())
 }))).then(()=>{
  assert.equal(rows.length,jobs.length)
  const results=Object.fromEntries(policies.map(k=>[k,{gained:0,lost:0,Dive:0,Brawl:0,Poke:0}]))
  for(const pair of rows)for(const {plan,policy,...stats} of pair){
   const r=results[policy]
   for(const [k,v] of Object.entries(stats))r[k]=(r[k]||0)+v
   r[plan]+=stats.won
   if(stats.won>pair[0].won)r.gained++
   if(stats.won<pair[0].won)r.lost++
  }
  console.log(JSON.stringify({seed0,n,games:rows.length*policies.length,results},null,2))
 })
}
