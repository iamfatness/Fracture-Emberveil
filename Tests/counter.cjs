'use strict'
const assert=require('node:assert/strict')
const {match,step,heroes}=require('../Web/world')
const dt=1/60
const cmd=(a,fire=false,skill=false)=>({a,f:0,r:0,fire,skill})
function court(n=5,forge=false){
 const w=match(n,forge)
 for(const p of w.players){p.dead=30;p.human=true}
 const put=(i,x,y=0,h=0)=>Object.assign(w.players[i],{x,y,dead:0,h,hp:heroes[h][4]})
 const tank=put(0,0),rival=put(1,2)
 const tick=(a=cmd(0),b=cmd(Math.PI))=>step(w,w.players.map(p=>p===tank?a:p===rival?b:cmd(0)),dt)
 return {w,put,tank,rival,tick}
}
for(const [n,forge] of [[3,false],[5,true],[6,false]]){
 const {tank,tick}=court(n,forge)
 tick(cmd(0,false,true),cmd(Math.PI,true))
 assert.equal(tank.counterUntil,undefined)
}
{
 const {tank,rival,put,tick}=court()
 tank.y=.6
 const ally=put(2,-1.2,0,7)
 Object.assign(rival,{x:4,h:1})
 tick(cmd(0,false,true),cmd(Math.PI,true))
 assert.equal(tank.hp,320)
 assert.ok(ally.coveredAt&&tank.counterUntil)
 assert.equal(ally.counterUntil,undefined)
}
for(const mode of ['guard','behind','signed','wide','normal','ally','expire','died','reverse']){
 const {w,tank,rival,put,tick}=court()
 if(mode==='ally')put(2,-1.1,0,1)
 if(mode==='reverse')w.players.reverse()
 if(mode==='died')tank.hp=5
 tick(cmd(mode==='behind'?Math.PI:0,false,true),cmd(Math.PI,true))
 if(mode==='behind'||mode==='died'){
  assert.equal(tank.counterUntil,undefined)
  continue
 }
 assert.ok(tank.counterUntil>w.time)
 if(mode==='expire')for(let i=0;i<145;i++)tick()
 tick(cmd(mode==='wide'?.53:0,true,mode!=='normal'),cmd(Math.PI,false,mode==='guard'))
 const push=['signed','reverse','ally'].includes(mode)
 assert.equal(!!rival.pushLeft,push,mode)
 assert.equal(!!tank.counterUntil,['normal','wide'].includes(mode))
 assert.equal(rival.hp,320-(mode==='guard'?9.75:39))
 for(let i=0;i<16;i++)tick()
 assert.ok(Math.abs(rival.x-(push?3.6:2))<1e-6)
 assert.equal(rival.pushLeft,undefined)
}
{
 const {w,tank,rival,tick}=court()
 tank.x=w.radius-2.75;rival.x=w.radius-.75
 tick(cmd(0,false,true),cmd(Math.PI,true))
 assert.equal(w.zone,3)
 tick(cmd(0,true,true))
 for(let i=0;i<15;i++)tick()
 assert.equal(w.zone,1)
 assert.ok(w.score[0]>0)
}
{
 const {tank,rival,put,tick}=court()
 const nearer=put(3,1.5,.4)
 tick(cmd(0,false,true),cmd(Math.PI,true))
 tick(cmd(0,true,true))
 assert.ok(rival.pushLeft&&!nearer.pushLeft)
 assert.equal(nearer.hp,281)
}
{
 const {tank,rival,tick}=court()
 tank.y=rival.y=5;tank.x=3.6;rival.x=5.6
 tick(cmd(0,false,true),cmd(Math.PI,true))
 tick(cmd(0,true,true))
 for(let i=0;i<18;i++)tick()
 assert.ok(rival.x>5.6&&rival.x<=6.07)
}
{
 const {tank,rival,tick}=court()
 tick(cmd(0,true,true),cmd(Math.PI,true))
 assert.ok(tank.counterUntil&&!rival.pushLeft)
 for(let i=0;i<40;i++)tick()
 tick(cmd(0,true,true),cmd(Math.PI,true))
 assert.ok(!tank.counterUntil&&rival.pushLeft)
}
console.log('PASS guard counter, optional trigger, angle, opposing guard, simultaneous contact, scoring and pier')
