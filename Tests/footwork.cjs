'use strict'
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const read=name=>fs.readFileSync('Web/'+name+'.js','utf8')
const lib=vm.runInNewContext([read('world'),read('predict'),read('sound'),read('feedback'),
 ';const angle=0;({trackCombat,getFeedback:()=>feedback,match,resetPrediction,acceptPose,predictPose,vaelContact,slidePastPlayers})'].join('\n'))
const {match,resetPrediction,acceptPose,predictPose,vaelContact,slidePastPlayers}=lib
for(const hz of [60,144,240]){
 for(const [n,forge] of [[5,false],[5,true],[3,false],[6,false]]){
  for(const ally of [false,true])for(const side of [-1,1]){
   const w=match(n,forge,[0,1]),p=w.players[0],q=w.players[ally?2:1]
   const radius=ally?(n===5&&!forge?1.36:1.26):1.68
   w.players.forEach(player=>player.dead=5)
   const component=3.4/Math.SQRT2
   Object.assign(p,{x:0,y:0,h:0,dead:0,vx:component,vz:side*component})
   Object.assign(q,{x:radius,y:0,dead:0})
   const snapshot=JSON.stringify(w)
   const cmd={a:0,f:1,r:side,jump:false}
   resetPrediction();acceptPose(p,100,100)
   let last=0
   for(let i=0;i<=Math.ceil(hz/10);i++){
    const shown=predictPose(w,0,cmd,100+Math.min(100,1000*i/hz))
    assert.ok(Math.hypot(q.x-shown.x,q.y-shown.y)>=radius-1e-8)
    assert.ok(side*shown.y>=last)
    last=side*shown.y
   }
   assert.ok(last>.22)
   assert.equal(JSON.stringify(w),snapshot)
   if(n===5&&!forge&&!ally&&side===1)console.log(hz,'Hz predicted lateral travel, cm',(100*last).toFixed(2))
  }
 }
}
// An angled slide alongside one player may point into the next player or a pier.
const w=match(5,false,[0,1]),p=w.players[0],q=w.players[1],b=w.players[3]
Object.assign(p,{x:0,y:0})
Object.assign(q,{x:1.68,y:0})
Object.assign(b,{x:0,y:1.68})
for(const neighbors of [[p,q,b],[p,b,q]]){
 const pose={...p,x:.05,y:.05}
 slidePastPlayers(neighbors,p,pose,0,0,true)
 assert.equal(pose.x,0);assert.equal(pose.y,0)
}
Object.assign(q,{x:-12.59,y:5.68})
const wall={...p,x:-12.54,y:4.05}
slidePastPlayers([p,q],p,wall,-12.59,4,true)
assert.ok(wall.x<=-12.58&&wall.y<=4.00001)
lib.trackCombat(w,0,100)
Object.assign(p,{kills:2,contact:p.contact+1,amount:-34,sweepCount:2,sweepDamage:68})
lib.trackCombat(w,0,150)
lib.trackCombat(w,0,180)
assert.equal(lib.getFeedback().blows,2)
assert.equal(lib.getFeedback().impactAt,150)
assert.equal(lib.getFeedback().events.length,1)
assert.equal(vaelContact(100,undefined,260),0)
assert.equal(vaelContact(100,99,260),0)
assert.equal(vaelContact(100,371,400),0)
assert.equal(vaelContact(100,200,220),0)
assert.equal(vaelContact(100,200,286),1)
assert.equal(vaelContact(100,360,408),1)
assert.equal(vaelContact(100,360,520),0)
console.log('PASS lateral prediction, adjacent players, pier and confirmed impact timing')
