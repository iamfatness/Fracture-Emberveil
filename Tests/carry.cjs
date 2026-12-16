'use strict'
const assert=require('node:assert/strict')
const {carryPose}=require('../Web/carry')
for(const hz of [30,60,144,240]){
 const p={h:0,x:0,y:0,lift:0,land:0,vy:0},s={},dt=1/hz
 const pose=()=>carryPose(s,p,0,dt,0)
 pose()
 for(let i=0;i<hz;i++){p.y+=3*dt;pose()}
 assert.ok(Math.abs(s.phase-8.55)<1e-6)
 assert.ok(Math.abs(s.side-3/4.2)<1e-5)
 for(let i=0;i<hz;i++){p.y-=3*dt;pose()}
 assert.ok(s.side<-.7)
 const phase=s.phase
 for(let i=0;i<hz;i++)pose()
 assert.equal(s.phase,phase)
 assert.ok(s.stride<.00001&&Math.abs(s.side)<.00001)
 p.lift=.8;p.vy=4
 for(let i=0;i<hz*.2;i++)pose()
 assert.ok(s.air>.68)
 p.vy=-4
 for(let i=0;i<hz*.2;i++)pose()
 assert.ok(s.air<-.6)
 p.lift=p.vy=0;p.land=.8;pose();assert.ok(s.drop>.9)
 p.land=.25;pose();assert.ok(s.drop<0)
 p.x+=4.5;pose()
 assert.equal(s.phase,0);assert.equal(s.drop,0)
 p.x+=.06;p.dead=3;pose()
 assert.equal(s.phase,0)
}
console.log('Distance phase, lateral reversal, idle, lift, impact, movement cast and defeat passed at 30–240 Hz')
