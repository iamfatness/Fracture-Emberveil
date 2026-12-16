'use strict'
// A socket callback can run between the animation frame timestamp and draw.
// Use a steady walk so any backward step comes from timing alone.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const read=f=>fs.readFileSync(require.resolve('../Web/'+f+'.js'),'utf8')
const {match,acceptPose,predictPose,resetPrediction}=vm.runInNewContext(
 read('world')+'\n'+read('predict')+'\n;({match,acceptPose,predictPose,resetPrediction})')
let worst=0
for(const hz of [60,144,240]){
 resetPrediction()
 const w=match(5,false,[1,2]),p=w.players[0],walk={a:0,f:1,r:0,jump:false}
 for(const other of w.players)if(other!==p)other.dead=30
 Object.assign(p,{x:0,y:0,vx:3.4,vz:0,lift:0,vy:0,h:0})
 let next=1000,previous,reversals=0,peak=0
 for(let i=0;i<=hz;i++){
  const now=1000+1000*i/hz
  if(next<=now+1e-6){
   const sent=next-60
   w.players[0]={...p,x:3.4*(sent-1000)/1000}
   acceptPose(w.players[0],sent,next+1.5)
   next+=1000/30
  }
  const x=(predictPose(w,0,walk,now)||w.players[0]).x
  if(i>hz*.15){
   if(x<previous)reversals++
   peak=Math.max(peak,Math.abs(x-previous-3.4/hz))
  }
  previous=x
 }
 console.log(hz,'Hz backward frames',reversals,'peak step error cm',(100*peak).toFixed(3))
 worst=Math.max(worst,peak)
}
assert.ok(worst<.00001)
