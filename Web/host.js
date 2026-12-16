async function permitted(key,env){
 if(!env.INVITE||!key)return false
 if(key===env.INVITE)return true
 // Optional one-week invitation. Bind expiration into the digest.
 if(!/^[0-9a-f]{64}$/.test(env.GUEST_DIGEST||'')||!/^\d{13}\.[0-9a-f]{64}$/.test(key))return false
 const remaining=Number(key.slice(0,13))-Date.now()
 if(remaining<=0||remaining>604800000)return false
 const digest=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(key))
 return Array.from(new Uint8Array(digest),n=>n.toString(16).padStart(2,'0')).join('')===env.GUEST_DIGEST
}
export default {async fetch(req,env){
 const url=new URL(req.url),q=url.searchParams
 if(!await permitted(q.get('key'),env))return new Response('Private Emberveil playtest. Use your invite link.',{status:403})
 if(url.pathname==='/')return new Response(page,{headers:{'Content-Type':'text/html;charset=utf-8','Referrer-Policy':'no-referrer','Cache-Control':'no-store'}})
 if(url.pathname!='/play'||req.headers.get('Upgrade')!=='websocket'||req.headers.get('Origin')!==url.origin||!/^[-a-f0-9]{36}$/.test(q.get('room'))||!/^([356])$/.test(q.get('n'))||!/^([0-8])$/.test(q.get('hero'))||!['west','east','team'].every(k=>q.get(k)===null||(k==='team'?/^[01]$/:/^[012]$/).test(q.get(k))))return new Response('Invalid room',{status:400})
 return env.COURT.get(env.COURT.idFromName('v14-'+q.get('room')+q.get('n')+'-'+(q.get('west')||0)+(q.get('east')||2)+(q.get('map')==='forge'?'-forge':''))).fetch(req)
}}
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
 this.peers.set(s,id)
 let last=0,seen=Date.now()
 const leave=()=>{
 if(!this.peers.delete(s))return
 this.w.players[id].human=false;delete this.inputs[id]
 if(!this.peers.size){clearInterval(this.timer);this.timer=null}
 }
 s.addEventListener('close',leave);s.addEventListener('error',leave)
 s.addEventListener('message',e=>{
 let now=Date.now();if(now-last<20||typeof e.data!=='string'||e.data.length>260)return
 last=now
 try{let {a,f,r,fire,skill,alt,ultimate,pitch=0,jump,stamp}=JSON.parse(e.data)
 if([a,f,r,pitch].every(Number.isFinite)&&Math.abs(pitch)<=1.21&&Math.abs(f)<=1&&Math.abs(r)<=1){let prev=this.inputs[id]
 this.inputs[id]={a,f,r,pitch,alt:!!alt||!!prev?.alt,ultimate:!!ultimate||!!prev?.ultimate,jump:!!jump||!!prev?.tapJump,fire:!!fire||!!prev?.tapFire,skill:!!skill||!!prev?.tapSkill,
 tapJump:!!jump||!!prev?.tapJump,tapFire:!!fire||!!prev?.tapFire,tapSkill:!!skill||!!prev?.tapSkill,
 stamp:Number.isSafeInteger(stamp)?stamp:0,held:[!!jump,!!fire,!!skill],seenAt:now};seen=now}
 }catch{}
 })
 s.stale=()=>Date.now()-seen>20000
 if(!this.timer){
 let previous=Date.now(),credit=0
 this.timer=setInterval(()=>{
 const now=Date.now()
 // Integer tick credit avoids drift when timer callbacks arrive late.
 // Discard stalls beyond 150 ms to bound catch-up work per broadcast.
 credit+=Math.min(150,Math.max(0,now-previous))*60
 previous=now
 if(credit<1000)return
 for(const m of Object.values(this.inputs))if(Date.now()-m.seenAt>450){
  m.f=m.r=0;m.alt=m.ultimate=false;m.fire=m.jump=m.skill=false;m.held=[false,false,false]
 }
 while(credit>=1000&&this.w.win<0){
 credit-=1000
 step(this.w,this.inputs,1/60)
 for(const m of Object.values(this.inputs)){
  ;[m.jump,m.fire,m.skill]=m.held
  m.alt=m.ultimate=false;m.tapFire=m.tapSkill=m.tapJump=false
 }
 }
 const state=JSON.stringify(this.w,(k,v)=>typeof v==='number'?Math.round(v*1000)/1000:v)
 for(let [peer,i] of this.peers){
 try{peer.send('{"id":'+i+',"echo":'+(this.inputs[i]?.stamp||0)+',"w":'+state+'}')
 if(this.w.win>=0||peer.stale()||this.w.time>720)peer.close(1000,'Round ended')
 }catch{try{peer.close()}catch{}}
 }
 },50)
 }
 }
 return new Response(null,{status:101,webSocket:client})
 }}
