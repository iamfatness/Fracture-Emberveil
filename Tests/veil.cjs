'use strict'
const assert=require('node:assert/strict')
const {match,heroes,step}=require('../Web/world')
const dt=1/60
const aim=(a=0,fire=false)=>({a,f:0,r:0,fire})
function duel(n=5,forge=false){
 const w=match(n,forge)
 for(const p of w.players){p.dead=30;p.human=true}
 function put(i,h,x,y=0){
  return Object.assign(w.players[i],{x,y,h,dead:0,hp:heroes[h][4]})
 }
 const tank=put(0,0,0)
 return {w,tank,put}
}
for(const side of [-1,1])for(const degrees of [0,69.99,70,70.01,90,180]){
 const {w,tank,put}=duel()
 const rival=put(1,0,2.5)
 step(w,[{...aim(side*degrees*Math.PI/180),skill:true},aim(Math.PI,true)],dt)
 const front=degrees<=70
 assert.equal(tank.hp,320-(front?9.75:39))
 assert.equal(tank.veilHit,front)
 assert.equal(!!rival.hitVeil,front)
}
for(const [n,forge] of [[3,false],[6,false],[5,true]]){
 const {w,tank,put}=duel(n,forge)
 put(1,0,-2)
 step(w,[{...aim(),skill:true},aim(0,true)],dt)
 assert.equal(tank.hp,310.25)
}
for(const reverse of [false,true])for(const lethal of [false,true]){
 const {w,tank,put}=duel()
 const front=put(1,1,4),back=put(3,1,-4)
 if(lethal)tank.hp=10
 if(reverse)w.players.reverse()
 step(w,w.players.map(p=>p===tank?{...aim(),skill:true}:aim(p===front?Math.PI:0,true)),dt)
 assert.equal(tank.hp,lethal?0:303.75)
 assert.equal(tank.veilHit,false)
 assert.equal(Math.abs(tank.from),Math.PI)
 assert.equal(back.amount,4*front.amount)
 assert.equal(front.amount+back.amount,lethal?-10:-16.25)
 assert.equal(back.kills,Number(lethal))
}
for(const front of [false,true]){
 const {w,tank,put}=duel()
 put(2,6,0,2).active=1
 put(1,0,front?2:-2)
 step(w,[{...aim(),skill:true},aim(front?Math.PI:0,true)],dt)
 assert.equal(tank.hp,320-39*(front?.25:.65))
}
for(const turn of [false,true]){
 const {w,tank,put}=duel()
 const caster=put(1,6,6)
 step(w,[{...aim(),skill:true},aim(Math.PI,true)],dt)
 caster.x=-6
 for(let i=0;i<15;i++)step(w,[aim(turn?Math.PI:0)],dt)
 assert.equal(tank.hp,320-34*(turn?1:.25))
 assert.ok(Math.abs(tank.from)<1e-6)
}
{
 const {w,tank,put}=duel()
 put(1,0,2)
 tank.active=dt
 step(w,[aim(),aim(Math.PI,true)],dt)
 assert.equal(tank.hp,281)
}
console.log('PASS Veil edges, other courts, crossfire, assists, projectile travel, expiry')
