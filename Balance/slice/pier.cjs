'use strict'
// Same Tala duel from both spawns. Only retreat timing and opening accuracy vary.
const {match,step,heroes,ray}=require('../../Web/world')
const assert=require('node:assert/strict')
function retreat(side,delay,miss=false,boost=false){
 const w=match(5,false),s=side?-1:1
 for(const p of w.players){p.dead=30;p.human=true}
 function place(i,x){
  return Object.assign(w.players[i^side],{x:x*s,y:2.8*s,dead:0,h:1,hp:heroes[1][4]})
 }
 const shooter=place(0,2),runner=place(1,9)
 let hidden=null
 for(let i=0;i<180&&!runner.dead;i++){
  const dx=runner.x-shooter.x,dy=runner.y-shooter.y,d=Math.hypot(dx,dy)
  const attack={a:Math.atan2(dy,dx)+(miss&&!i?.12:0),f:0,r:0,fire:true}
  const move={a:Math.atan2(-dy,-dx),f:0,r:i>=delay&&s*runner.y<5?-1:0,alt:boost&&i===delay}
  step(w,{[side]:attack,[1-side]:move},1/60)
  if(!runner.dead){
   const x=runner.x-shooter.x,y=runner.y-shooter.y,len=Math.hypot(x,y)
   if(ray(shooter.x,shooter.y,x/len,y/len)<len)hidden??=i+1
   else assert.equal(hidden,null)
  }
 }
 return {hp:runner.hp,hidden}
}
const windows=[]
for(const [condition,miss,boost] of [['tracking',false,false],['missed opening',true,false],['Slipstream',false,true]]){
 let last=-1
 for(let delay=0;delay<=100;delay++){
  const left=retreat(0,delay,miss,boost)
  assert.deepEqual(retreat(1,delay,miss,boost),left)
  if(left.hp>0){
   assert.equal(delay,last+1)
   assert.ok(left.hidden>delay)
   last=delay
  }
 }
 assert.ok(last>0&&last<100)
 windows.push(last)
 console.log(condition,{lastStartTick:last,ms:Math.round(last*1000/60),...retreat(0,last,miss,boost)})
}
assert.ok(windows[1]>windows[0]&&windows[2]>windows[0])
