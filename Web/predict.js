// Rebuild a short display-only path from the last accepted server pose. The
// server owns every combat event, movement ability, death and scoring decision.
const intentHistory=[]
let poseAt=0,echoAt=0,lastPose=null
function resetPrediction(){
 intentHistory.length=0
 lastPose=null;poseAt=echoAt=0
}
function acceptPose(p,stamp,received){
 if(!lastPose||lastPose.h!==p.h||p.dead||lastPose.dead||dist(lastPose,p)>1.4){
  intentHistory.length=0
 }
 lastPose=p
 poseAt=received
 echoAt=stamp>0?Math.min(received,stamp):received
 while(intentHistory.length>1&&intentHistory[1].at<=echoAt)intentHistory.shift()
}
function predictPose(world,slot,cmd,now){
 const p=world.players[slot]
 if(!lastPose||p.dead||world.win>=0||now-poseAt>150||now<poseAt)return null
 const tail=intentHistory.at(-1)
 if(!tail||tail.f!==cmd.f||tail.r!==cmd.r||tail.jump!==cmd.jump||Math.abs(tail.a-cmd.a)>.003){
  intentHistory.push({at:now,a:cmd.a,f:cmd.f,r:cmd.r,jump:cmd.jump})
  if(intentHistory.length>32)intentHistory.shift()
 }
 const pose={...p}
 const slice=world.n===5&&!world.forge
 blocks=courtBlocks(world.forge,world.n)
 let cursor=Math.max(echoAt,now-100,intentHistory[0].at),i=0
 while(cursor<now-.001){
  while(i+1<intentHistory.length&&intentHistory[i+1].at<=cursor+.001)i++
  const m=intentHistory[i],end=Math.min(now,cursor+1000/60,intentHistory[i+1]?.at??Infinity)
  const dt=(end-cursor)/1000
  const ground=floorAt(world.forge,pose.x,pose.y)
  if(m.jump&&!pose.jumping&&pose.lift<=ground+.001)pose.vy=5.35
  pose.jumping=m.jump;pose.vy-=15*dt;pose.lift+=pose.vy*dt
  const x=pose.x,y=pose.y
  moveOnCourt(world,pose,m,dt,ground,Math.cos(m.a),Math.sin(m.a),slice)
  // Avoid advancing into another player's capsule. Do not push that player.
  for(const other of world.players){
   if(other===p||other.dead||Math.abs(pose.lift-other.lift)>1.65)continue
   const gap=other.team===p.team?(slice?1.36:1.26):1.68
   const d=dist(pose,other)
   if(d<gap&&d<Math.hypot(x-other.x,y-other.y)){
    pose.x=x;pose.y=y
    break
   }
  }
  cursor=end
 }
 return pose
}
