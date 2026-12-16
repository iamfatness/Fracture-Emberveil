'use strict'
// Evaluate one formation parameter offline without changing the playable revision.
const assert=require('node:assert/strict')
const {Worker,isMainThread,parentPort,workerData}=require('node:worker_threads')
if(!isMainThread){
 const {game}=require('./run.cjs')
 const rows=[]
 for(let j=workerData.start;j<24;j+=2)for(const b of [0,1])for(const side of [0,1]){
  const row=game({seed:3100001+j*37,map:0,a:2,b,variant:'reference',split:'formation'},side,workerData.offset)
  rows.push({key:[j,b,side].join('-'),opponent:row.b,win:row.winner===side,seconds:row.seconds,timeout:row.winner<0})
 }
 parentPort.postMessage(rows)
}else{
 async function run(){
 const report={}
 await Promise.all([1.5,0,-.85].map(async offset=>{
  const batches=await Promise.all([0,1].map(start=>new Promise((resolve,reject)=>{
   const worker=new Worker(__filename,{workerData:{start,offset}})
   worker.once('message',resolve);worker.once('error',reject)
  })))
  report[offset]=batches.flat()
 }))
 const summary={}
 for(const offset of [1.5,0,-.85]){
  summary[offset]={}
  for(const opponent of ['Brawl','Dive']){
   const games=report[offset].filter(r=>r.opponent===opponent)
   assert.equal(games.length,48)
   assert.ok(!games.some(r=>r.timeout))
   const original=r=>report[1.5].find(o=>o.key===r.key).win
   summary[offset][opponent]={wins:games.filter(r=>r.win).length,games:games.length,
    gained:games.filter(r=>r.win&&!original(r)).length,lost:games.filter(r=>!r.win&&original(r)).length}
  }
 }
 console.log(JSON.stringify(summary,null,2))
 }
 run().catch(e=>{console.error(e);process.exitCode=1})
}
