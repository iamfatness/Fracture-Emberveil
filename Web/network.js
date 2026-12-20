// Predict only walking on a private copy. Every snapshot replaces the base pose.
// The Worker samples held commands, so replay is an estimate, capped at 150 ms.
function networkSession(){
 const sent=new Map(),history=[],acks=[],gaps=[],corrections=[]
 let seq=0,lastAck=0,last=null,remainder=0,pose=null
 function predict(w,m){
  const ground=floorAt(w.forge,pose.x,pose.y)
  movePlayer(w,pose,m,1/60,ground,Math.cos(m.a),Math.sin(m.a))
 }
 function summary(values){
  if(!values.length)return null
  const sorted=values.slice().sort((a,b)=>a-b)
  const percentile=p=>+sorted[Math.ceil(sorted.length*p)-1].toFixed(3)
  return {samples:values.length,p50:percentile(.5),p95:percentile(.95),max:percentile(1)}
 }
 return {
  get pose(){return pose},
  send(now){
   sent.set(++seq,now)
   sent.delete(seq-64)
   return seq
  },
  receive(w,id,ack,now){
   if(last!==null)gaps.push(now-last)
   const p=w.players[id]
   const reset=!pose||pose.dead||p.dead||w.win>=0||now-last>250||!Number.isSafeInteger(ack)
   last=now
   if(ack>lastAck&&sent.has(ack)){
    acks.push(now-sent.get(ack))
    lastAck=ack
   }
   const previous=pose
   pose={...p}
   if(reset){history.length=0;remainder=0;return}
   while(history.length&&history[0].seq<=ack)history.shift()
   for(const entry of history)predict(w,entry.m)
   corrections.push(dist(previous,pose))
  },
  advance(w,id,m,dt,now){
   if(now-last>250){
    pose=null;history.length=0;remainder=0
    return
   }
   if(!pose||w.players[id].dead||w.win>=0)return
   remainder+=dt
   while(remainder>=1/60){
    remainder-=1/60
    if(history.length>=9)continue
    history.push({seq:seq+1,m})
    predict(w,m)
   }
  },
  status(now){
   if(now-last>250)return 'Waiting for server'
   return 'Ack '+(acks.length?Math.round(acks.at(-1))+' ms':'…')+'   Gap '+(gaps.length?Math.round(gaps.at(-1))+' ms':'…')
  },
  report(){return {inputAckMs:summary(acks),snapshotGapMs:summary(gaps),correctionMeters:summary(corrections)}}
 }
}
