'use strict'
// Observe the Brawl side only. An ally counts once per simulation tick
// even if the same guard screened more than one incoming hit on that tick.
const {match,step,decide,ray,heroes,comps}=require('../../Web/world.js')
for(const escort of [false,true])for(const other of [0,1,2]){
 let cass=0,vael=0,entryTime=0,losses=0,vaelDown=0
 let screens=0,activations=0,coveredStarts=0,entries=0,passes=0
 const start=process.argv.includes("--holdout")?101:1
 for(let seed=start;seed<start+10;seed++)for(let team=0;team<=1;team++){
  const plans=team?[other,1]:[1,other],w=match(5,false,plans)
  for(const p of w.players)p.human=true
  const tank=w.players[team],seen=new Set(),covered=new Set()
  let orders=[],active=0
  while(w.tick<20*60){
   if(w.tick%6===0)orders=decide(w,plans,seed,w.tick/6,ray,heroes,1,undefined,undefined,
     escort?undefined:null)
   step(w,orders,1/60)
   if(w.tick===300){
    cass+=w.players[team+2].hp;vael+=tank.hp;vaelDown+=Number(tank.dead>0)
    losses+=w.players.filter(p=>p.team===team&&p.dead).length
   }
   if(tank.active>active)activations++
   active=tank.active
   for(const p of w.players){
    if(p===tank||p.team!==team)continue
    if(p.coveredAt===w.time){screens++;covered.add(p.uid)}
    if(!p.dead&&!seen.has(p.uid)&&Math.hypot(p.x,p.y)<w.radius){
     entryTime+=w.time;entries++;seen.add(p.uid)
     if(covered.has(p.uid))passes++
    }
   }
  }
  if(covered.size)coveredStarts++
 }
 console.log({escort,against:comps[other],openings:20,activations,screens,coveredStarts,entries,passes,
  meanEntry:entryTime/entries,cassAt5:cass/20,vaelAt5:vael/20,downAt5:losses,vaelDown})
}
