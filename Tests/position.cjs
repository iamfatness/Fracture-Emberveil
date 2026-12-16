'use strict'
const assert=require('node:assert/strict')
const {match,step,decide,heroes,ray}=require('../Web/world')
const stand={f:0,r:0,a:0},dt=1/60
function fixture(style,side){
 const w=match(5,false,[style,style])
 for(const p of w.players){p.dead=60;p.human=true}
 const s=side?-1:1
 const put=(i,h,x,y)=>Object.assign(w.players[i^side],{dead:0,h,x:s*x,y:s*y,hp:heroes[h][4]})
 return {w,put,s}
}
for(const side of [0,1]){
 // With matched kits, one missed opening or a well-timed sidestep should decide the mirror.
 for(const error of [0,.09]){
  const {w,put}=fixture(2,side)
  const p=put(0,1,-3,0),q=put(1,1,3,0)
  for(let i=0;i<180&&!p.dead&&!q.dead;i++){
   const a=side*Math.PI
   step(w,{[side]:{...stand,fire:true,a:a+(i?0:error)},[1-side]:{...stand,fire:true,a:a+Math.PI}},dt)
  }
  assert.ok(p.dead)
  assert.equal(q.hp,error?12:0)
 }
 for(const dodge of [0,1]){
  const {w,put}=fixture(2,side)
  put(0,6,-5,0)
  const q=put(1,1,5,0)
  for(let i=0;i<24;i++)step(w,{[side]:{...stand,fire:i===0,a:side*Math.PI},[1-side]:{...stand,r:dodge}},dt)
  assert.equal(q.hp,dodge?155:121)
 }
 // Exposing a shoulder beyond the pier opens the damage lane. Retreat breaks it.
 for(const y of [2.8,4.6]){
  const {w,put}=fixture(2,side)
  put(0,1,2,y)
  const q=put(1,1,9,y)
  step(w,{[side]:{...stand,a:side*Math.PI,fire:true}},dt)
  assert.equal(q.hp,y<3?142:155)
 }
 // Same targets, different plans. Opening the far lane matters only while isolated.
 for(const style of [0,1,2])for(const rescue of [false,true]){
  const {w,put}=fixture(style,side)
  const p=put(0,1,-4,0)
  const near=put(1,1,1,-2)
  put(3,0,1,-3.5)
  const far=put(5,2,2.8,3)
  if(rescue)put(7,0,3,4)
  const order=decide(w,w.plans,17,0,ray,heroes,0)[side]
  const aim=!rescue&&style!==1?far:near
  assert.equal(order.a,Math.atan2(aim.y-p.y,aim.x-p.x))
 }
}
console.log('PASS mirrored duels, dodge timing, pier sight and composition response')
