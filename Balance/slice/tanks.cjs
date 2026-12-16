'use strict'
const {Worker,isMainThread,parentPort,workerData}=require('node:worker_threads')
const assert=require('node:assert/strict')
const fs=require('node:fs')
const {game}=require('./run.cjs')
const {heroes,comps}=require('../../Web/world')
const ids=[0,3,6]
if(!isMainThread){
  for(const job of workerData) for(const side of [0,1]){
    const r=game(job,side)
    assert.ok(r.winner>=0 && r.score[r.winner]===100)
    const tanks=[side,1-side].map((team,i)=>{
      const p=r.stats[team]
      assert.equal(p.hero,heroes[job.tanks[i]][0])
      return {name:p.hero,won:+(r.winner===team),deaths:p.deaths,on:p.on,alive:p.alive}
    })
    parentPort.postMessage({seed:r.seed,plans:[r.a,r.b],side,tanks,revision:r.revision})
  }
}else{
  const n=Number(process.argv[2]||32),start=Number(process.argv[3]||17000001)
  assert.ok(Number.isSafeInteger(n)&&n>0&&n<=1000&&Number.isSafeInteger(start)&&start>=0)
  const jobs=[],rows=[]
  for(let j=0;j<n;j++) for(const [a,b] of [[0,1],[1,2],[2,0]])
    for(const x of ids) for(const y of ids)
      jobs.push({seed:start+j*37,map:0,a,b,tanks:[x,y],variant:'reference',split:'crossover'})
  Promise.all(Array.from({length:5},(_,i)=>new Promise((resolve,reject)=>{
    const w=new Worker(__filename,{workerData:jobs.filter((_,j)=>j%5===i)})
    w.on('message',r=>rows.push(r))
    w.on('error',reject)
    w.on('exit',code=>code?reject(Error(String(code))):resolve())
  }))).then(()=>{
    assert.equal(rows.length,jobs.length*2)
    const matrix={}
    for(const plan of comps){
      matrix[plan]={}
      for(const id of ids){
        const name=heroes[id][0],foes=ids.map(h=>heroes[h][0])
        const cell=matrix[plan][name]={wins:0,games:0,deaths:0,on:0,alive:0,vs:Object.fromEntries(foes.map(f=>[f,0]))}
        for(const r of rows){
          const i=r.plans.indexOf(plan)
          if(i<0||r.tanks[i].name!==name)continue
          const t=r.tanks[i]
          cell.games++
          cell.wins+=t.won
          cell.vs[r.tanks[1-i].name]+=t.won
          for(const k of ['deaths','on','alive'])cell[k]+=t[k]
        }
        assert.equal(cell.games,n*12)
      }
    }
    fs.writeFileSync('output/tanks-'+start+'.json',JSON.stringify(rows),{flag:'wx'})
    console.log(JSON.stringify({revision:rows[0].revision,n,start,games:rows.length,matrix},null,2))
  })
}
