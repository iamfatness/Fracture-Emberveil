'use strict'
// Hold matchup and bot intent fixed. Disable only Vael's manual block in control.
const {game}=require('./run.cjs')
for(const enabled of [false,true]){
 let deaths=0,seconds=0,opening=0,contact=0,n=0
 for(const seed of [1,2,3,4,71,72])for(const b of [0,2])for(const side of [0,1]){
  let fell=null,fight=null
  const r=game({seed,a:1,b,variant:'reference',orderPolicy(w,orders){
   if(!enabled&&orders[side])orders[side].block=false
  },observe(w){
   const p=w.players[side]
   if(p.dead)fell??=w.time
   if(p.hurt||p.blockHit)fight??=w.time
  }},side)
  n++
  deaths+=r.stats[side].deaths
  seconds+=r.seconds
  opening+=fell??r.seconds
  contact+=fight??r.seconds
 }
 console.log({enabled,n,deathsPerMinute:deaths*60/seconds,openingLife:opening/n,firstIncoming:contact/n})
}
