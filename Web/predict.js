// Rebuild a short display-only path from the last accepted server pose. The
// server owns every combat event, movement ability, death and scoring decision.
const intentHistory=[]
let poseAt=0,echoAt=0,lastPose=null
function resetPrediction(){
 delivery.length=0
 remoteFrames.length=0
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
// Keep the part of a predicted step that runs along a nearby player.
// Each projection is relative to the original position so overlapping snapshots
// cannot push the camera out, and a second contact cannot push through the first.
function slidePastPlayers(players,owner,pose,x,y,slice){
 for(let pass=0;pass<4;pass++){
  let clear=true
  for(const other of players){
   if(other===owner||other.dead||Math.abs(pose.lift-other.lift)>1.65)continue
   const gap=other.team===owner.team?(slice?1.36:1.26):1.68
   const nx=x-other.x,ny=y-other.y,start=Math.hypot(nx,ny)
   const limit=Math.min(gap,start)
   if(start<1e-8||dist(pose,other)>=limit-1e-8)continue
   if(pass===3){pose.x=x;pose.y=y;return}
   const dx=pose.x-x,dy=pose.y-y
   const correction=(start*(limit-start)-dx*nx-dy*ny)/(start*start)
   pose.x=x;pose.y=y
   const tx=dx+nx*correction,ty=dy+ny*correction
   slide(pose,Math.abs(tx)<1e-10?0:tx,Math.abs(ty)<1e-10?0:ty)
   clear=false
  }
  if(clear)return
 }
}
function predictPose(world,slot,cmd,now){
 const p=world.players[slot]
 // The animation timestamp can precede a socket callback already processed
 // this frame. Replay from the echoed input clock, even on that first draw.
 if(!lastPose||p.dead||world.win>=0||now-poseAt>150)return null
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
  const ground=floorAt(world.forge,pose.x,pose.y,world.n)
  if(m.jump&&!pose.jumping&&pose.lift<=ground+.001)pose.vy=5.35
  pose.jumping=m.jump;pose.vy-=15*dt;pose.lift+=pose.vy*dt
  const x=pose.x,y=pose.y
  moveOnCourt(world,pose,m,dt,ground,Math.cos(m.a),Math.sin(m.a),slice)
  slidePastPlayers(world.players,p,pose,x,y,slice)
  cursor=end
 }
 return pose
}

// Play remote movement against the server tick timeline. Three ticks of history
// absorb a normal two-tick update plus one tick of delivery variation.
const remoteFrames=[]
let remoteEpoch=0,remoteCursor=0,remoteAt=0
function acceptRemote(world,received){
 const tick=world.tick,last=remoteFrames.at(-1),epoch=received-tick*1000/60
 if(!last||tick<=last.tick||tick-last.tick>9||received-last.received>150){
  remoteFrames.length=0;remoteEpoch=epoch;remoteCursor=tick;remoteAt=received
 }else{
  // A single late message must not change the direction or speed of every hero.
  // Queued messages can arrive almost together after a stall. If the old
  // timeline trails by over two extra snapshots, rebase on fresh evidence.
  if(epoch<remoteEpoch-70)remoteEpoch=epoch
  else remoteEpoch+=Math.max(-1,Math.min(1,(epoch-remoteEpoch)*.08))
 }
 remoteFrames.push({tick,received,players:world.players})
 if(remoteFrames.length>8)remoteFrames.shift()
}
function remotePair(now){
 const latest=remoteFrames.at(-1)
 if(!latest||now-latest.received>150)return null
 // Spread phase correction across frames so a 1 ms packet adjustment
 // cannot add 24% to the apparent speed on a 240 Hz display.
 if(remoteCursor<remoteFrames[0].tick||latest.tick-remoteCursor>7){
  remoteCursor=Math.min(latest.tick,Math.max(remoteFrames[0].tick,latest.tick-3))
  remoteAt=now
  remoteEpoch=latest.received-latest.tick*1000/60
 }
 const target=(now-remoteEpoch)*.06-3
 const elapsed=Math.max(0,now-remoteAt)*.06
 remoteAt=Math.max(remoteAt,now)
 const delta=target-remoteCursor
 const advance=remoteCursor===remoteFrames[0].tick?Math.max(0,delta):
  Math.max(elapsed*.97,Math.min(elapsed*1.03,delta))
 remoteCursor=Math.min(latest.tick,remoteCursor+advance)
 while(remoteFrames.length>2&&remoteFrames[1].tick<=remoteCursor)remoteFrames.shift()
 const [a,b]=remoteFrames
 if(!b)return null
 return {a:a.players,b:b.players,t:(remoteCursor-a.tick)/(b.tick-a.tick)}
}
function sampleRemote(q,i,pair){
 if(!pair||q.dead)return
 const a=pair.a[i],b=pair.b[i],t=pair.t
 if(!a||!b||a.dead||b.dead||a.h!==q.h||b.h!==q.h||
    dist(a,b)>1.4||dist(b,q)>1.4||Math.abs(a.lift-b.lift)>1.4)return
 q.x=a.x+(b.x-a.x)*t;q.y=a.y+(b.y-a.y)*t;q.lift=a.lift+(b.lift-a.lift)*t
 const turn=b.a-a.a
 q.a=a.a+Math.atan2(Math.sin(turn),Math.cos(turn))*t
}

// Separate the host clock, transport gaps and local rendering. No wall-clock
// synchronization is needed because each rate uses a single clock domain.
const delivery=[]
function recordDelivery(tick,serverMs,received){
 if(!Number.isFinite(serverMs))return
 const prev=delivery.at(-1)
 if(prev&&(tick<=prev.tick||serverMs<=prev.serverMs))delivery.length=0
 delivery.push({tick,serverMs,received})
 if(delivery.length>91)delivery.shift()
}
function deliveryStats(now){
 if(delivery.length<3)return 'Measuring network…'
 const first=delivery[0],last=delivery.at(-1)
 if(now-last.received>200)return 'Waiting for server'
 const elapsed=last.serverMs-first.serverMs
 const hz=(last.tick-first.tick)*1000/elapsed
 const gaps=delivery.slice(1).map((s,i)=>s.received-delivery[i].received).sort((a,b)=>a-b)
 return 'SIM '+hz.toFixed(1)+' Hz  NET '+(1000*gaps.length/elapsed).toFixed(1)+' Hz  P95 '+Math.round(gaps[Math.ceil(gaps.length*.95)-1])+' ms'
}
