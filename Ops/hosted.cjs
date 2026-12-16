'use strict'
// One isolated 5v5 or 6v6 room. Never print the invite, room ID, player state or socket errors.
const fs=require('node:fs'), WS=require('ws'), path=require('node:path')
const decode=require('node:vm').runInNewContext(fs.readFileSync(path.join(__dirname,'../Web/wire.js'),'utf8')+';decodeWorld')
const n=process.argv[2]==='--private-5v5'?5:6,clients=2*n
const heroes=n===5?[0,7,2,4,5]:[3,4,5,1,2,0]
// Model a constant-speed remote actor with measured arrival times and ideal
// display scheduling. No graphics, combat state or player recordings.
function playback(trace,hz){
 const source=fs.readFileSync(path.join(__dirname,'../Web/predict.js'),'utf8')
 const {acceptRemote,remotePair}=require('node:vm').runInNewContext(
  source+';({acceptRemote,remotePair})')
 let j=0,last,held=0,total=0,reversed=0,maxHold=0,consecutive=0
 for(let t=trace[0].now;t<trace.at(-1).now;t+=1000/hz){
  while(j<trace.length&&trace[j].now<=t){
   const {tick,now}=trace[j++]
   acceptRemote({tick,players:[tick]},now)
  }
  const pair=remotePair(t)
  const x=pair?pair.a[0]+(pair.b[0]-pair.a[0])*pair.t:trace[j-1].tick
  if(t>trace[0].now+1000){
   total++
   if(x<last-1e-7)reversed++
   if(Math.abs(x-last)<1e-7){held++;consecutive++}else consecutive=0
   maxHold=Math.max(maxHold,consecutive)
  }
  last=x
 }
 return {hz,held,total,reversed,longestHoldMs:+(maxHold*1000/hz).toFixed(1)}
}
function run(key){
 const pauses=[],local=[]
 let beat=performance.now()
 const probe=setInterval(()=>{
  const now=performance.now()
  if(start&&now-start>=1000&&now-beat>25)local.push({from:beat,to:now})
  beat=now
 },10)
 const origin='https://fracture.iamfatness.us',room=crypto.randomUUID()
 const peers=[],views=new Map(),gaps=[],server=[],ages=[],ticks=[],trace=[]
 let done=false,bytes=0,start,damage=false
 const deadline=setTimeout(()=>finish(false),75000)
 const timer=setInterval(()=>{
  if(start&&performance.now()-start>=61000)return finish(true)
  for(const [i,s] of peers.entries())if(s.readyState===WS.OPEN){
   const v=views.get(i)
   s.send(JSON.stringify({a:i%2*Math.PI,f:v&&Math.abs(v.x)>2?1:0,r:0,fire:true,skill:true,stamp:Date.now()}))
  }
 },34)
 function dist(a){
  a.sort((x,y)=>x-y)
  return Object.fromEntries([50,95,99,100].map(p=>['p'+p,+a[Math.ceil(p*a.length/100)-1].toFixed(2)]))
 }
 function finish(ok){
  if(done)return
  done=true
  clearTimeout(deadline);clearInterval(probe)
  clearInterval(timer)
  for(const s of peers)s.terminate()
  const all=[...views.values()]
  if(!ok||!damage||all.length!==clients||new Set(all.map(v=>v.id)).size!==clients||
   new Set(all.map(v=>v.round)).size!==1||all.some(v=>v.count<900||v.acks<900)){
   console.error('Incomplete private timing sample', {
    complete:ok,damage,seats:all.length,unique:new Set(all.map(v=>v.id)).size,
    rounds:new Set(all.map(v=>v.round)).size,minCount:all.length?Math.min(...all.map(v=>v.count)):0,
    minAcks:all.length?Math.min(...all.map(v=>v.acks)):0
   })
   process.exitCode=1
   return
  }
  const v=all[0],seconds=(v.now-v.first.now)/1000
  // Count sockets silent together at each gap midpoint. This measures
  // shared pauses on one machine, without attributing them to the network.
  const midpoints=pauses.map(p=>{
   const t=(p.from+p.to)/2
   return {gapMs:+(p.to-p.from).toFixed(2),hostMs:p.host,
    peers:new Set(pauses.filter(q=>q.from<t&&q.to>t).map(q=>q.i)).size,
    localMs:+Math.max(0,...local.filter(q=>q.from<t&&q.to>t).map(q=>q.to-q.from)).toFixed(2)}
  }).sort((a,b)=>b.gapMs-a.gapMs)
  const longGaps={isolated:midpoints.filter(p=>p.peers===1).length,
   allSeats:midpoints.filter(p=>p.peers===clients).length,
   hostOver75:midpoints.filter(p=>p.hostMs>75).length,
   localOver25:midpoints.filter(p=>p.localMs>25).length,
   longest:midpoints[0]||null}
  console.log(JSON.stringify({seconds,clients,longGaps,hostHz:(v.tick-v.first.tick)*1000/(v.ms-v.first.ms),
   serverMs:dist(server),deliveryMs:dist(gaps),ticksPerSnapshot:dist(ticks),echoAgeMs:dist(ages),
   modeledPeerZero:[60,144,240].map(hz=>playback(trace,hz)),intervals:gaps.length,over75:gaps.filter(x=>x>75).length,snapshotsPerSecond:v.count/seconds,
   perClientKiBps:bytes/1024/clients/seconds},null,2))
 }
 for(let i=0;i<clients;i++){
  const u=new URL('wss://fracture.iamfatness.us/play')
  u.search=new URLSearchParams({key,room,n,west:0,east:0,map:'court',wire:1,hero:heroes[i>>1],team:i%2})
  const s=new WS(u,{origin,handshakeTimeout:10000})
  peers.push(s)
  s.on('error',()=>finish(false)).on('close',()=>finish(false))
  s.on('message',data=>{
   if(done)return
   try{
    const now=performance.now(),{id,echo,serverMs:ms,w:packet}=JSON.parse(data)
    if(packet.wire!==1)return finish(false)
    const w=decode(packet),prev=views.get(i)
    if(w.players.filter(p=>p.human).length!==clients)return
    if(!Number.isFinite(ms)||!w.roundId||
     (prev&&(prev.id!==id||prev.round!==w.roundId||prev.tick>=w.tick)))return finish(false)
    const v={now,id,ms,tick:w.tick,round:w.roundId,x:w.players[id].x,count:0,acks:0}
    views.set(i,v)
    if(!start&&views.size===clients)start=now
    if(!start||now-start<1000)return
    damage ||= w.players.some(p=>p.hurt)
    v.first=prev.first||{now,ms,tick:w.tick}
    if(!prev.first)return
    v.count=prev.count+1
    v.acks=prev.acks+Number(!!echo)
    gaps.push(now-prev.now)
    if(now-prev.now>75)pauses.push({i,from:prev.now,to:now,host:ms-prev.ms})
    bytes+=data.length
    if(!i){trace.push({tick:v.tick,now});server.push(ms-prev.ms);ticks.push(w.tick-prev.tick)}
    if(echo)ages.push(Date.now()-echo)
   }catch{finish(false)}
  })
 }
}
if(!['--private-5v5','--private-6v6'].includes(process.argv[2]))throw Error('Explicit --private-5v5 or --private-6v6 required')
let key
try{key=new URL(fs.readFileSync(0,'utf8').trim()).searchParams.get('key')}catch{}
if(!key)throw Error('Pipe the private invite URL on stdin')
run(key)
