'use strict'
// Paired fixed-input probe. Change only how far the test player advances.
// No steering, retargeting, evasive action or casts from that slot.
const {match,join,step,decide,ray,heroes}=require('../../Web/world')
const assert=require('node:assert/strict')
function probe(hero,side,seed,stop){
 const plans=side?[2,1]:[1,2]
 const w=match(5,false,plans),id=join(w,hero,side),p=w.players[id]
 assert.equal(p.team,side)
 for(const q of w.players)q.human=true
 const a=Math.atan2(-p.y,-p.x)
 let commands,advanced=true,alive5=false,contact5=false,point5=false
 for(let t=0;t<480;t++){
  if(t%6===0)commands=decide(w,plans,seed,t/6,ray,heroes)
  if(Math.hypot(p.x,p.y)<=stop||t>=225)advanced=false
  commands[id]={a,f:+advanced,r:0,fire:t>=78}
  step(w,commands,1/60)
  if(t<300&&p.contact>0)contact5=true
  if(p.dead)break
  if(t<300&&Math.hypot(p.x,p.y)<=w.radius)point5=true
  if(t===299)alive5=true

 }
 return {alive5,contact5,point5,alive8:w.tick===480&&!p.dead}
}
for(const hero of [1,2])for(const stop of [0,6,8]){
 const rows=[]
 for(let i=0;i<12;i++)for(const side of [0,1])rows.push(probe(hero,side,5100001+37*i,stop))
 console.log(heroes[hero][0],stop,rows.length,Object.fromEntries(Object.keys(rows[0]).map(k=>[k,rows.filter(r=>r[k]).length])))
}
