'use strict'
// Change only the treated tank's decision to use E. Keep all combat values fixed.
const {Worker,isMainThread,parentPort,workerData}=require('node:worker_threads')
const {game}=require('./run.cjs')
const {lineups,heroes,comps}=require('../../Web/world')
const assert=require('node:assert/strict')
const policies={
  default:undefined,
  hold(cmd){cmd.skill=false},
  wait(cmd,p,w){
    if(p.h===0)cmd.skill &&= p.hp<=200
    else cmd.skill &&= w.players.some(q=>q.team===p.team&&!q.dead&&q.h%3===2&&Math.hypot(p.x-q.x,p.y-q.y)<4)
  }
}
if(!isMainThread){
  for(const job of workerData){
    const stats={}
    for(const [name,tankPolicy] of Object.entries(policies)){
      const r=game({...job,tankPolicy},job.side)
      assert.ok(r.winner>=0)
      const p=r.stats[job.side]
      stats[name]={win:+(r.winner===job.side),casts:p.casts,deaths:p.deaths,revision:r.revision}
    }
    parentPort.postMessage({hero:heroes[job.tanks[0]][0],plan:comps[job.a],stats})
  }
}else{
  const jobs=[],rows=[],seed0=18000001
  for(let i=0;i<12;i++)for(const a of [0,1,2])for(const b of [0,1,2])if(a!==b)
    for(const tank of [0,3])for(const side of [0,1])
      jobs.push({a,b,side,tanks:[tank,lineups[b][0]],seed:seed0+37*i,variant:'reference',map:0})
  Promise.all(Array.from({length:5},(_,i)=>new Promise((resolve,reject)=>{
    const w=new Worker(__filename,{workerData:jobs.filter((_,j)=>j%5===i)})
    w.on('message',r=>rows.push(r))
    w.on('error',reject)
    w.on('exit',code=>code?reject(Error(String(code))):resolve())
  }))).then(()=>{
    assert.equal(rows.length,jobs.length)
    const results={}
    for(const {hero,stats,plan} of rows){
      for(const [key,s] of Object.entries(stats)){
        const group=results[hero]??={}
        const cell=group[key]??={games:0,wins:0,casts:0,deaths:0,gained:0,lost:0,byPlan:{Dive:0,Brawl:0,Poke:0}}
        cell.games++;cell.wins+=s.win;cell.byPlan[plan]+=s.win
        cell.casts+=s.casts;cell.deaths+=s.deaths
        if(s.win>stats.default.win)cell.gained++
        if(s.win<stats.default.win)cell.lost++
      }
    }
    console.log(JSON.stringify({seed0,revision:rows[0].stats.default.revision,games:jobs.length*3,results},null,2))
  })
}
