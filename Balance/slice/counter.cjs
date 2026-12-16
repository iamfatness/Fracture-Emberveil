'use strict'
// Identical starting orders and seeds, both spawns. Baseline suppresses
// counter resolution only. Every other rule stays live in both simulations.
const {match,step,decide,ray,heroes,comps}=require('../../Web/world.js')
const start=process.argv.includes('--holdout')?201:101
for(const other of [0,1,2]){
 const summary=[]
 for(const enabled of [false,true]){
  let blocks=0,pushes=0,exits=0,enemySeconds=0,deaths=0,score=0,gain=0
  for(let seed=start;seed<start+10;seed++)for(let team=0;team<=1;team++){
   const plans=team?[other,1]:[1,other],w=match(5,false,plans)
   for(const p of w.players)p.human=true
   const tank=w.players[team],pending=new Set()
   let orders=[],last=false
   while(w.tick<20*60){
    if(w.tick%6===0)orders=decide(w,plans,seed,w.tick/6,ray,heroes)
    const alive=!tank.dead
    step(w,orders,1/60,undefined,enabled?undefined:null)
    if(!last&&tank.counterSpent)blocks++
    last=!!tank.counterSpent
    if(alive&&tank.dead)deaths++
    if(tank.counterAt===w.time)pushes++
    for(const p of w.players){
     if(p.team===team)continue
     const inside=Math.hypot(p.x,p.y)<w.radius
     if(!p.dead&&inside)enemySeconds+=1/60
     if(p.pushedAt===w.time&&inside)pending.add(p)
     if(pending.has(p)){
      if(p.dead||!p.pushLeft)pending.delete(p)
      if(!p.dead&&!inside){exits++;pending.delete(p)}
     }
    }
   }
   score+=w.score[team];gain+=w.score[team]-w.score[1-team]
  }
  summary.push({enabled,blocks,pushes,exits,deaths,enemySeconds:+(enemySeconds/20).toFixed(2),
   score:+(score/20).toFixed(2),margin:+(gain/20).toFixed(2)})
 }
 console.log(comps[other],JSON.stringify(summary))
}
