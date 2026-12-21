async function permitted(key,env){
 if(!env.INVITE||!key)return false
 if(key===env.INVITE)return true
 // Keep the original guest link valid when issuing a fresh playtest invitation.
 if(!/^\d{13}\.[0-9a-f]{64}$/.test(key))return false
 const remaining=Number(key.slice(0,13))-Date.now()
 if(remaining<=0||remaining>604800000)return false
 const digest=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(key))
 const hex=Array.from(new Uint8Array(digest),n=>n.toString(16).padStart(2,'0')).join('')
 return hex===env.GUEST_DIGEST||hex===env.GUEST_PLAYTEST_DIGEST
}
export default {async fetch(req,env){
 const url=new URL(req.url),q=url.searchParams
 if(!await permitted(q.get('key'),env))return new Response('Private Emberveil playtest. Use your invite link.',{status:403})
 if(url.pathname==='/')return new Response(page,{headers:{'Content-Type':'text/html;charset=utf-8','Referrer-Policy':'no-referrer','Cache-Control':'no-store'}})
 if(url.pathname!='/play'||req.headers.get('Upgrade')!=='websocket'||req.headers.get('Origin')!==url.origin||!/^[-a-f0-9]{36}$/.test(q.get('room'))||!/^([356])$/.test(q.get('n'))||!/^([0-8])$/.test(q.get('hero'))||!['west','east','team'].every(k=>q.get(k)===null||(k==='team'?/^[01]$/:/^[012]$/).test(q.get(k))))return new Response('Invalid room',{status:400})
 return env.COURT.get(env.COURT.idFromName('v14-'+q.get('room')+q.get('n')+'-'+(q.get('west')||0)+(q.get('east')||2)+(q.get('map')==='forge'?'-forge':''))).fetch(req)
}}
// Use the remaining fraction of a tick to schedule the next wake-up.
// Never repay a long suspension with more than nine steps or a burst of sends.
function startCourtClock(advance,publish){
 let previous=Date.now(),credit=0,pending=0,stopped=false,handle
 function pulse(){
  if(stopped)return
  const now=Date.now()
  credit+=Math.min(150,Math.max(0,now-previous))*60
  previous=Math.max(previous,now)
  let ended=false
  while(credit>=1000&&!ended){
   credit-=1000
   ended=advance(now)
   pending++
  }
  if(pending>=2||ended){
   pending%=2
   publish(now)
  }
  if(!stopped&&!ended){
   const work=Math.max(0,Date.now()-previous)
   handle=setTimeout(pulse,Math.max(1,Math.ceil((1000-credit)/60)-work))
  }
 }
 handle=setTimeout(pulse,17)
 return ()=>{stopped=true;clearTimeout(handle)}
}
export class Court {
 constructor(){this.peers=new Map();this.inputs={}}
 async fetch(req){
 const q=new URL(req.url).searchParams
 if(!this.peers.size){
  this.w=match(+q.get('n'),q.get('map')==='forge',[+(q.get('west')||0),+(q.get('east')||2)])
  // Replay identity is never used to join a room or authorize access.
  this.w.roundId=crypto.randomUUID()
 }
 let id=join(this.w,+q.get('hero'),q.has('team')?+q.get('team'):-1)
 const [client,s]=Object.values(new WebSocketPair())
 s.accept()
 if(id<0)s.close(1000,'Hero or role occupied. Choose another hero or team.')
 else{
 s.compact=q.get('wire')==='1'
 this.peers.set(s,id)
 let seen=Date.now(),refill=seen,allowance=80,pending=null
 const leave=()=>{
 if(!this.peers.delete(s))return
 pending=null
 this.w.players[id].human=false;delete this.w.players[id].run;delete this.inputs[id]
 if(!this.peers.size){this.timer?.();this.timer=null}
 }
 s.addEventListener('close',leave);s.addEventListener('error',leave)
 function replenish(now){
  allowance=Math.min(80,allowance+Math.max(0,now-refill))
  refill=Math.max(now,refill)
 }
 const accepted=[0,0,0,0,0]
 const consume=()=>{
  const {data,now}=pending
  pending=null
  allowance-=20
  try{
   const {a,f,r,fire,skill,alt,ultimate,pitch=0,jump,block,stamp,taps}=JSON.parse(data)
   if(![a,f,r,pitch].every(Number.isFinite)||Math.abs(pitch)>1.21||Math.abs(f)>1||Math.abs(r)>1)return
   const prev=this.inputs[id]
   // Use the existing per-connection input clock. Legacy clients omit stamp.
   if(stamp!==undefined&&(!Number.isSafeInteger(stamp)||stamp<0))return
   if(prev?.stamp>0&&!(stamp>prev.stamp))return
   // All updates share an ordered socket. Accept a recent press only once,
   // even if it appears again after cooldown or the next packet arrives late.
   const pressed=i=>{
    const at=taps?.[i]
    if(!Number.isSafeInteger(stamp)||!Number.isSafeInteger(at)||at<=accepted[i]||
       at>stamp||stamp-at>150)return false
    accepted[i]=at
    return true
   }
   const tapJump=pressed(0)||!!jump||!!prev?.tapJump
   const tapFire=pressed(1)||!!fire||!!prev?.tapFire
   const tapSkill=pressed(2)||!!skill||!!prev?.tapSkill
   this.inputs[id]={a,f,r,pitch,block:!!block,tapJump,tapFire,tapSkill,jump:tapJump,fire:tapFire,skill:tapSkill,
    alt:pressed(3)||!!alt||!!prev?.alt,ultimate:pressed(4)||!!ultimate||!!prev?.ultimate,
    stamp:Number.isSafeInteger(stamp)?stamp:0,held:[!!jump,!!fire,!!skill],seenAt:now}
   seen=now
  }catch{}
 }
 s.addEventListener('message',e=>{
  if(!this.peers.has(s)||typeof e.data!=='string'||e.data.length>260)return
  const now=Date.now()
  replenish(now)
  // Reserve the final token for the newest input at the next simulation step.
  // Keep one unparsed message so a backed-up move cannot suppress a release.
  pending={data:e.data,now}
  if(allowance>=40)consume()
 })
 s.flushInput=now=>{
  if(!pending)return
  replenish(now)
  if(allowance>=20)consume()
 }
 s.stale=()=>Date.now()-seen>20000
 if(!this.timer){
 this.timer=startCourtClock(now=>{
 for(const peer of this.peers.keys())peer.flushInput(now)
 for(const m of Object.values(this.inputs))if(now-m.seenAt>450){
  m.f=m.r=0;m.alt=m.ultimate=false;m.block=m.fire=m.jump=m.skill=false;m.held=[false,false,false]
 }
 step(this.w,this.inputs,1/60)
 for(const m of Object.values(this.inputs)){
  ;[m.jump,m.fire,m.skill]=m.held
  m.alt=m.ultimate=false;m.tapFire=m.tapSkill=m.tapJump=false
 }
 return this.w.win>=0||this.w.time>720
 },now=>{
 const states=[]
 for(let [peer,i] of this.peers){
 const state=states[+peer.compact]??=encodeWorld(this.w,peer.compact)
 try{peer.send('{"serverMs":'+now+',"id":'+i+',"echo":'+(this.inputs[i]?.stamp||0)+',"run":'+JSON.stringify(this.w.players[i].run)+',"w":'+state+'}')
 if(this.w.win>=0||peer.stale()||this.w.time>720)peer.close(1000,'Round ended')
 }catch{try{peer.close()}catch{}}
 }
 })
 }
 }
 return new Response(null,{status:101,webSocket:client})
 }}
