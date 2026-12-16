'use strict'
const assert=require('node:assert/strict')
const {match,decide,ray,heroes}=require('../Web/world')
function crossing(side,{hidden=false,dead=false,late=false,forge=false,dive=false}={}){
 const s=side?-1:1
 const w=match(5,forge,side?[2,1]:[1,2])
 for(const p of w.players)p.dead=30
 const put=(slot,h,x,y)=>Object.assign(w.players[slot^side],{x:s*x,y:s*y,h,dead:0,hp:heroes[h][4]})
 const y=hidden?5:0
 const p=put(6,4,hidden?4:-6,y)
 put(0,0,p.x*s-.1,y-2)
 const rival=put(1,dive?3:6,hidden?9:-1,y)
 if(dead)rival.dead=5
 if(late)w.tick=360
 const input=gate=>decide(w,w.plans,1,w.tick/6,ray,heroes,0,undefined,gate)[p.uid]
 return [input(null),input(undefined)]
}
for(const side of [0,1]){
 const [before,after]=crossing(side)
 const dx=m=>m.f*Math.cos(m.a)-m.r*Math.sin(m.a)
 const dy=m=>m.f*Math.sin(m.a)+m.r*Math.cos(m.a)
 assert.ok(before.skill&&!after.skill&&Math.abs(dx(before))>.1)
 assert.ok(Math.abs(dx(after))<1e-8&&Math.abs(dy(before)-dy(after))<1e-8)
 for(const field of ['a','pitch','fire','alt','ultimate'])assert.equal(before[field],after[field])
 for(const flag of ['hidden','dead','late','forge','dive']){
  const [prior,current]=crossing(side,{[flag]:true})
  assert.deepEqual(current,prior,flag)
 }
}
console.log('PASS Kael opening, movement axes, both sides, visibility, timing and layout exclusions')
