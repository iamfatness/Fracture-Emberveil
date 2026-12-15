export default {async fetch(req,env){
 const url=new URL(req.url),q=url.searchParams
 if(q.get('key')!==env.INVITE||!env.INVITE)return new Response('Private Emberveil playtest. Use your invite link.',{status:403})
 if(url.pathname==='/')return new Response(page,{headers:{'Content-Type':'text/html;charset=utf-8','Referrer-Policy':'no-referrer','Cache-Control':'no-store'}})
 if(url.pathname!='/play'||req.headers.get('Upgrade')!=='websocket'||req.headers.get('Origin')!==url.origin||!/^[-a-f0-9]{36}$/.test(q.get('room'))||!/^([356])$/.test(q.get('n'))||!/^([012])$/.test(q.get('hero')))return new Response('Invalid room',{status:400})
 return env.COURT.get(env.COURT.idFromName(q.get('room')+q.get('n')+(q.get('map')==='forge'?'-forge':''))).fetch(req)
}}
export class Court {
 constructor(){this.peers=new Map();this.inputs={}}
 async fetch(req){
 const q=new URL(req.url).searchParams
 if(!this.peers.size)this.w=match(+q.get('n'),q.get('map')==='forge')
 let id=join(this.w,+q.get('hero'))
 const [client,s]=Object.values(new WebSocketPair())
 s.accept()
 if(id<0)s.close(1000,'Hero taken on both teams. Choose another.')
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
 let now=Date.now();if(now-last<20||typeof e.data!=='string'||e.data.length>200)return
 last=now
 try{let {a,f,r,fire,skill}=JSON.parse(e.data)
 if([a,f,r].every(Number.isFinite)&&Math.abs(f)<=1&&Math.abs(r)<=1){this.inputs[id]={a,f,r,fire:!!fire,skill:!!skill};seen=now}
 }catch{}
 })
 s.stale=()=>Date.now()-seen>20000
 if(!this.timer)this.timer=setInterval(()=>{
 for(let j=0;j<3;j++)step(this.w,this.inputs,1/60)
 const state=JSON.stringify(this.w,(k,v)=>typeof v==='number'?Math.round(v*1000)/1000:v)
 for(let [peer,i] of this.peers){
 try{peer.send('{"id":'+i+',"w":'+state+'}')
 if(this.w.win>=0||peer.stale()||this.w.time>720)peer.close(1000,'Round ended')
 }catch{try{peer.close()}catch{}}
 }
 },50)
 }
 return new Response(null,{status:101,webSocket:client})
 }}
