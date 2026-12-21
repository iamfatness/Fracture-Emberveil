'use strict'
const assert=require('node:assert/strict')
const {match,step,heroes,courtSize}=require('../Web/world')
const dt=1/60,stand={a:0,f:0,r:0},block={...stand,block:true}
function fixture(n=5,forge=false){
 const w=match(n,forge,[1,2])
 for(const p of w.players){p.human=true;p.dead=60}
 const put=(i,x,y=0,h=1)=>Object.assign(w.players[i],{x,y,h,dead:0,hp:heroes[h][4]})
 const vael=put(0,0,0,0)
 const tick=(a=block,b={...stand,a:Math.PI,fire:true})=>step(w,[a,b],dt)
 return {w,vael,put,tick}
}
assert.deepEqual(courtSize(false,5),[52.8,35.2])
for(const [n,forge] of [[5,true],[3,false],[6,false]]){
 assert.deepEqual(courtSize(forge,n),[36,26])
 const {vael,put,tick}=fixture(n,forge)
 put(1,4);tick()
 assert.equal(vael.hp,307)
}
for(const h of [0,1,6]){
 const {vael,put,tick}=fixture()
 put(1,2.5,0,h)
 for(let i=0;i<12;i++)tick({...block,fire:true})
 assert.equal(vael.hp,320)
 assert.ok(vael.blockHit>0)
 assert.equal(vael.shot,0)
 assert.equal(vael.slow,0)
 assert.equal(vael.pressure,0)
 tick({...stand,fire:true})
 assert.equal(vael.shot,1)
 assert.equal(vael.blocking,false)
}
{
 const {vael,put,tick}=fixture()
 put(1,-4);tick(block,{...stand,fire:true})
 assert.equal(vael.hp,307)
}
{
 const {vael,put,tick}=fixture()
 put(1,3,.65)
 const ally=put(2,-1.6,.65)
 tick()
 assert.equal(ally.hp,155)
 assert.ok(vael.blockHit)
}
{
 const {vael,put,tick}=fixture()
 for(let i=0;i<240;i++)tick()
 assert.equal(vael.blockLeft,0)
 put(1,3);tick()
 assert.equal(vael.hp,307)
 assert.ok(vael.exhausted)
 for(let i=0;i<410;i++)tick(stand,stand)
 assert.equal(vael.blockLeft,4)
 tick()
 assert.ok(vael.blocking)
}
// A blocked DPS shot must not apply pressure alongside an unblocked rear hit.
{
 const {w,vael,put}=fixture()
 put(1,4)
 put(3,-2,0,3)
 step(w,[block,{...stand,a:Math.PI,fire:true},null,{...stand,fire:true}],dt)
 assert.equal(vael.hp,277)
 assert.equal(vael.pressure,0)
}
for(const plan of [0,1,2]){
 const w=match(5,false,[plan,plan])
 for(let i=0;i<90;i++)step(w,{},dt)
 for(const p of w.players){
  assert.equal(p.hp,heroes[p.h][4])
  if(p.slot===1||p.slot===2)assert.ok(Math.abs(p.y)>7&&Math.abs(p.x)<19)
 }
}
console.log('PASS deep gates, flanks, frontal guard, allies, rear damage, exhaustion and release')
