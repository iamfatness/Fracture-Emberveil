'use strict'
const fs = require('node:fs')
const crypto = require('node:crypto')
const path = require('node:path')
const { Worker, isMainThread, workerData, parentPort } = require('node:worker_threads')
const engine = require.resolve('../../Web/world')
const revision = crypto.createHash('sha256').update(fs.readFileSync(engine)).digest('hex')
const {match, step, heroes, decide, ray, lineups, comps, floorAt} = require(engine)
const variants = ['reference','sharedTactics','noisyDps','slowDps','delaySkills','staggerUlt','tank','dps1','heal1','dps2','heal2','teamNovice']
const round = x => +x.toFixed(3)

// Treat one roster, preserving the intervention when it changes spawns.
function game({seed,map,a,b,variant,split,tanks,tankPolicy,observe,orderPolicy,crossing}, side, formationOffset) {
  const plans = side ? [b,a] : [a,b]
  const w = match(5, Boolean(map), plans)
  if (formationOffset !== undefined) w.pokeOffset=formationOffset
  const strategies = variant === 'sharedTactics' ? [1,1] : plans
  const slot = variants.indexOf(variant)-6
  if (slot >= 0 && slot < 5) {
    const p = w.players[slot*2+side]
    p.h = heroes.findIndex((_,i) => i%3 === p.h%3 && !lineups[a].slice(0,5).includes(i))
    p.hp = heroes[p.h][4]
  }
  if(tanks) {
    for(const team of [0,1]) {
      const p=w.players[team]
      p.h=tanks[team^side]
      p.hp=heroes[p.h][4]
    }
  }
  const stats = w.players.map(p=>{
    p.human=true
    return {hero:heroes[p.h][0],team:p.team,slot:p.slot,deaths:0,wait:[],back:[],ring:[],
      alive:0,on:0,high:0,guardedTicks:0,openTicks:0,casts:0,overlap:0,opening:null,contactAt:null}
  })
  const state = w.players.map(()=>({dead:false,contacts:0,hurt:0,ults:0}))
  const recovery=[[],[]], wipes=[0,0], broken=[null,null]
  let first=null, firstAt=null, orders=[]
  while(w.tick < 60*720 && w.win < 0) {
    if(w.tick%6===0) {
      const t=w.tick/6
      const next=decide(w,strategies,seed,t,ray,heroes,1,undefined,crossing)
      for(let i=side;i<10;i+=2) {
        const p=w.players[i], cmd=next[i]
        if (!cmd) continue
        if(p.slot===0 && tankPolicy) tankPolicy(cmd,p,w)
        if(variant==='teamNovice') cmd.a+=.12*Math.sin(seed+t*1.71+p.slot)
        if(variant==='noisyDps' && p.slot===1) cmd.a+=.12*Math.sin(seed+t*1.71)
        if((variant==='slowDps' && p.slot===1 || variant==='teamNovice') && t%2) next[i]=orders[i]
        if(variant==='delaySkills' && t%15<10) cmd.skill=cmd.alt=false
        if(variant==='staggerUlt' && w.players.some(q=>q.team===side && (q.ult || q.wind ||
          (q.slot<p.slot && q.charge>=100 && next[q.uid]?.ultimate)))) cmd.ultimate=false
      }
      if(orderPolicy)orderPolicy(w,next)
      orders=next
    }
    step(w,orders,1/60)
    if(observe)observe(w)
    const dead=[0,0], losses=[0,0]
    for(let i=0;i<10;i++) {
      const p=w.players[i], s=stats[i], prev=state[i]
      // Measure only living active frames. On simultaneous contacts the
      // authority reports the largest post-mitigation contribution.
      if(p.h===0 && p.active>0 && !p.dead && p.hurt>prev.hurt) {
        if(typeof p.veilHit!=='boolean')throw Error('Missing guard verdict')
        if(p.veilHit)s.guardedTicks++
        else s.openTicks++
      }
      if(p.dead) dead[p.team]++
      if(prev.dead && !p.dead) {
        s.wait.push(round(w.time-prev.fell))
        prev.fight=prev.point=prev.fell
      }
      if((p.hurt>prev.hurt || p.contact>prev.contacts) && !prev.dead) {
        s.contactAt ??= round(w.time)
        if(prev.fight!=null) {s.back.push(round(w.time-prev.fight)); prev.fight=null}
      }
      if(p.dead && !prev.dead) {
        losses[p.team]++
        prev.fell=w.time
        s.deaths++
      }
      if(!p.dead) {
        s.alive++
        if(floorAt(w.forge,p.x,p.y)>.4) s.high++
        if(p.x*p.x+p.y*p.y<w.radius*w.radius) {
          s.on++
          if(!s.deaths) s.opening ??= round(w.time)
          if(prev.point!=null) {s.ring.push(round(w.time-prev.point));prev.point=null}
        }
      }
      if(p.cd>0 && !prev.cd) s.casts++
      if(p.ults>prev.ults && w.players.some(q=>q!==p && q.team===p.team && q.ult)) s.overlap++
      prev.cd=p.cd; prev.dead=!!p.dead; prev.contacts=p.contact; prev.hurt=p.hurt; prev.ults=p.ults
    }
    if(first===null && (losses[0] || losses[1])) {
      first=losses[0] && losses[1] ? 'trade' : losses[0]?1:0
      firstAt=round(w.time)
    }
    for(let t=0;t<2;t++) {
      if(dead[t]>=3 && broken[t]===null) {broken[t]=w.time; wipes[t]++}
      if(broken[t]!==null && w.count[t]>=3) {
        recovery[t].push(round(w.time-broken[t]))
        broken[t]=null
      }
    }
  }
  stats.forEach((s,i)=>{
    const p=w.players[i]
    Object.assign(s,{shots:p.shot,contacts:p.contact,healing:round(p.heal),kills:p.kills,alts:p.alts,ults:p.ults})
  })
  return {revision,split,seed,map:map?'Foundry':'Basalt',a:comps[a],b:comps[b],variant,side,
    winner:w.win,first,firstAt,seconds:round(w.time),score:w.score.map(round),wipes,recovery,stats}
}

function jobs(n,mode,split,offset=0) {
  if(!Number.isSafeInteger(offset)||offset<0||offset>100000000)throw Error('Invalid seed offset')
  if(!Number.isInteger(n)||n<1||n>10000||!['pilot','full'].includes(mode)||!['train','holdout','reserve','confirm'].includes(split)) throw Error('Expected 1..10000 seeds, pilot|full, train|holdout|reserve|confirm')
  const out=[]
  for(let j=0;j<n;j++) {
    const seed=offset+(split==='train'?10101:split==='holdout'?900001:split==='reserve'?1900001:5100001)+j*37
    for(const map of [0,1]) for(const [x,y] of [[0,1],[1,2],[2,0]]) {
      const [a,b]=j%2?[y,x]:[x,y]
      for(const variant of mode==='full'?variants:['reference']) out.push({seed,map,a,b,variant,split})
    }
  }
  return out
}
if(!isMainThread && require.main===module) {
  for(const job of workerData) parentPort.postMessage([game(job,0),game(job,1)])
} else if(require.main===module) {
  const [file,n='1',mode='pilot',split='train']=process.argv.slice(2)
  const pending=jobs(Number(n),mode,split,Number(process.argv[6]||0))
  const workers=Number(process.env.EF_WORKERS || 2)
  if (!Number.isInteger(workers) || workers<1 || workers>6) throw Error('EF_WORKERS must be 1..6')
  const fd=fs.openSync(file,'wx')
  let count=0
  for(let id=0;id<workers;id++) {
    const worker=new Worker(__filename,{workerData:pending.filter((_,i)=>i%workers===id)})
    worker.on('message',pair=>{
      fs.writeSync(fd,pair.map(r=>JSON.stringify(r)+'\n').join(''))
      if(++count%50===0) console.log(new Date().toISOString(),count*2,'of',pending.length*2)
      if(count===pending.length) {
        fs.closeSync(fd)
        console.log(count*2,'games',revision)
      }
    })
  }
}
module.exports={game,jobs,variants}

