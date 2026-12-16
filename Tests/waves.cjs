'use strict'
const assert=require('node:assert/strict')
const {match,step,exitAngle,courtBlocks}=require('../Web/world')
const dt=1/60
function wave(plan,side,mask){
 const w=match(5,false,[plan,plan])
 for(const p of w.players){
  assert.ok(!p.pier)
  p.human=true
  p.dead=p.team===side&&(mask>>p.slot&1)?dt:30
 }
 step(w,{},dt)
 const group=w.players.filter(p=>!p.dead)
 const commands={}
 for(const p of group){
  assert.equal(p.shelter,1.25)
  assert.equal(p.a,exitAngle(p))
  assert.ok(p.pier&&Math.abs(p.x)>12.6)
  for(const [a,b,c,d] of courtBlocks(false,5))
   assert.ok(p.x<=a-.33||p.x>=c+.33||p.y<=b-.33||p.y>=d+.33)
  for(const q of group)if(q!==p)assert.ok(Math.hypot(p.x-q.x,p.y-q.y)>=1.36)
  commands[p.uid]={a:p.a,f:1,r:0}
 }
 const arrival={}
 for(let i=1;i<=240;i++){
  step(w,commands,dt)
  for(const p of group){
   if(i>75)assert.ok(!p.shelter)
   if(Math.hypot(p.x,p.y)<w.radius)arrival[p.slot]??=i
  }
  if(Object.keys(arrival).length===group.length)return arrival
 }
 assert.fail('Forward input failed to reach ring within four seconds '+JSON.stringify({plan,side,mask,arrival}))
}
let returns=0,slowest=0
for(let plan=0;plan<3;plan++)for(let mask=1;mask<32;mask++){
 const west=wave(plan,0,mask),east=wave(plan,1,mask)
 assert.deepEqual(east,west)
 returns+=Object.keys(west).length*2
 slowest=Math.max(slowest,...Object.values(west))
}
for(const [n,forge] of [[3,false],[6,false],[3,true],[5,true],[6,true]]){
 const w=match(n,forge,[0,1]),p=w.players[0],x=p.x,y=p.y
 p.dead=dt
 step(w,{},dt)
 assert.ok(!p.pier&&p.x===x&&p.y===y)
}
console.log('PASS mirrored return waves',returns,'slot returns, slowest',slowest,'ticks')
