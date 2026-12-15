const {match,step,heroes}=require('../Web/world')
const assert=require('node:assert/strict')
const idle={a:0,f:0,r:0},fire={...idle,fire:true},skill={...idle,skill:true}
function setup(){
 const w=match(3,false,[0,2])
 for(const p of w.players){p.human=true;p.dead=30}
 const put=(i,h,x,y=0)=>Object.assign(w.players[i],{x,y,h,dead:0,hp:heroes[h][4]})
 const tick=(inputs={})=>step(w,inputs,1/60)
 return {w,put,tick}
}
for(const reverse of [false,true]){
 const {w,put,tick}=setup()
 const cass=put(0,7,-2),near=put(1,1,-1),mid=put(3,2,0),far=put(5,8,1)
 if(reverse)w.players.reverse()
 tick({[w.players.indexOf(cass)]:fire})
 assert.equal(near.hp,120);assert.equal(mid.hp,162.5);assert.equal(far.hp,155)
 assert.equal(near.pressure,1.25);assert.equal(far.pressure,0)
 for(let i=0;i<75;i++)tick()
 assert.equal(mid.pressure,0)
}
for(const reverse of [false,true]){
 const {w,put,tick}=setup()
 const korr=put(0,3,-5),target=put(1,0,.5),iskar=put(5,8,2)
 target.pressure=1
 if(reverse)w.players.reverse()
 tick({[w.players.indexOf(korr)]:skill,[w.players.indexOf(iskar)]:skill})
 assert.equal(target.slow,0);assert.equal(target.pressure,0)
}
for(const [x,power] of [[6,13],[8,13],[10,11.7],[16,8.45]]){
 const {put,tick}=setup()
 put(0,1,-8);const target=put(1,0,x-8)
 tick({0:fire})
 assert.ok(Math.abs(target.hp-(320-power))<.001)
}
for(const [d,expected] of [[6,34],[7,34],[8,51]]){
 const {put,tick}=setup()
 put(0,8,0);const target=put(2,0,2);target.hp=100;target.pressure=1
 put(4,2,-d);tick({0:fire})
 assert.ok(Math.abs(target.hp-100-expected*.7)<.001)
}
{
 const {put,tick}=setup()
 put(0,1,-2);const a=put(1,0,0),b=put(3,6,2)
 a.hp=b.hp=1;tick({0:fire})
 for(let i=0;i<30;i++)tick()
 tick({0:fire});assert.ok(a.dead&&b.dead&&Math.abs(a.dead-b.dead)<1e-8)
 for(let i=0;i<310;i++)tick()
 assert.equal(a.dead,0);assert.equal(b.dead,0);assert.equal(a.pressure,0)
}
console.log('PASS fan order, cleanse priority, falloff, pressure, isolated healing and regroup')
