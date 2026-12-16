const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const read=f=>fs.readFileSync(require.resolve('../Web/'+f),'utf8')
const lib=vm.runInNewContext(read('world.js')+'\n'+read('predict.js')+'\n;({match,step,acceptPose,predictPose,resetPrediction})')
const {match,step,acceptPose,predictPose,resetPrediction}=lib
const move={a:0,f:1,r:0,jump:false}
for(const forge of [true,false])for(const n of [3,5,6]){
 resetPrediction()
 const w=match(n,forge,[1,2]),p=w.players[0]
 for(const q of w.players){q.human=true;if(q!==p)q.dead=30}
 acceptPose(p,0,100)
 const initial=JSON.stringify(w)
 predictPose(w,0,move,100)
 const next=predictPose(w,0,move,150)
 assert.ok(next.x>p.x)
 assert.equal(initial,JSON.stringify(w))
 const actual=structuredClone(w)
 for(let j=0;j<3;j++)step(actual,{0:move},1/60)
 assert.ok(Math.abs(next.x-actual.players[0].x)<1e-7)
 assert.equal(predictPose(w,0,move,251),null)
 p.dead=1
 assert.equal(predictPose(w,0,move,155),null)
}
const w=match(5,false,[1,2]),p=w.players[0]
function fresh(x,y){
 resetPrediction()
 Object.assign(p,{x,y,vx:3.4})
 acceptPose(p,0,100)
 predictPose(w,0,move,100)
 return predictPose(w,0,move,200)
}
assert.ok(fresh(-12.6,4).x<=-12.58)
Object.assign(w.players[1],{x:1.68,y:0})
assert.equal(fresh(0,0).x,0)
w.players[1].dead=1
assert.ok(fresh(0,0).x<=.341)
const turn={a:Math.PI,f:1,r:0,jump:true}
predictPose(w,0,turn,200)
acceptPose({...p},200,204)
const response=predictPose(w,0,turn,240)
assert.ok(response.lift>0&&response.vx<3.4)
console.log('PASS motion prediction, authority, walls, contact, stale input, reversal and jump')
