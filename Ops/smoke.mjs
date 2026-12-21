import {createHash,randomBytes} from 'node:crypto'
const guest=Date.now()+3600000+'.'+randomBytes(32).toString('hex')
const fresh=Date.now()+3600000+'.'+randomBytes(32).toString('hex')
const digest=value=>createHash('sha256').update(value).digest('hex')
import {Miniflare,convertV4MiniflareOptions} from 'miniflare'
import assert from 'node:assert/strict'
import {setTimeout as sleep} from 'node:timers/promises'
import {readFileSync} from 'node:fs'
import {runInNewContext} from 'node:vm'
const unpack=runInNewContext(readFileSync('../Web/wire.js','utf8')+';decodeWorld')
const origin='https://test.invalid',room=crypto.randomUUID(),secret=crypto.randomUUID()
const mf=new Miniflare(convertV4MiniflareOptions({workers:[{name:"slice",modules:true,script:readFileSync('../Web/worker.mjs','utf8'),
 compatibilityDate:JSON.parse(readFileSync(new URL('./wrangler.jsonc',import.meta.url),'utf8')).env.production.compatibility_date,durableObjects:{COURT:{className:'Court',useSQLite:true}},bindings:{INVITE:secret,GUEST_DIGEST:digest(guest),GUEST_PLAYTEST_DIGEST:digest(fresh)}}]}))
const peers=[],lags=[],intervals=[],gaps=[],tickDeltas=[],serverGaps=[]
let measuring=false,bytes=0
function distribution(series){
 if(!series.length)return null
 series.sort((a,b)=>a-b)
 return Object.fromEntries([.5,.95,.99,1].map(p=>['p'+Math.round(100*p),+series[Math.ceil(series.length*p)-1].toFixed(2)]))
}
try{
 assert.equal((await mf.dispatchFetch(origin)).status,403)
 assert.equal((await mf.dispatchFetch(origin+'/?key=invalid')).status,403)
 assert.equal((await mf.dispatchFetch(origin+'/?key='+fresh)).status,200)
 const allowed=await mf.dispatchFetch(origin+'/?key='+guest)
 assert.equal(allowed.status,200)
 assert.ok(!(await allowed.text()).includes(guest))
 assert.equal((await mf.dispatchFetch(origin+'/?key='+guest.replace(/^./,'9'))).status,403)
 assert.equal((await mf.dispatchFetch(origin+'/?key='+guest.slice(0,-1)+(guest.endsWith('1')?'0':'1'))).status,403)
 const worker=(await import('../Web/worker.mjs')).default
 for(const key of [Date.now()-1+'.'+guest.split('.')[1],Date.now()+8*86400000+'.'+guest.split('.')[1],'invalid']){
  const request=new Request(origin+'/?key='+key)
  assert.equal((await worker.fetch(request,{INVITE:secret,GUEST_DIGEST:digest(key)})).status,403)
  assert.equal((await worker.fetch(request,{INVITE:secret,GUEST_PLAYTEST_DIGEST:digest(key)})).status,403)
 }
 for(const env of [{INVITE:secret},{GUEST_DIGEST:digest(guest)}]){
  assert.equal((await worker.fetch(new Request(origin+'/?key='+guest),env)).status,403)
 }
 const page=await mf.dispatchFetch(origin+'/?key='+secret)
 assert.equal(page.status,200)
 assert.equal(page.headers.get('referrer-policy'),'no-referrer')
 assert.equal(page.headers.get('cache-control'),'no-store')
 const html=await page.text()
 assert.ok(!html.includes(secret))
 assert.ok(html.replaceAll('\r\n','\n')===readFileSync('../Web/Basalt-Court.html','utf8').replaceAll('\r\n','\n'),'Hosted game drifted from the generated page')
 const heroes=[3,4,5,1,2,0]
 for(let i=0;i<12;i++){
  const q=new URLSearchParams({room,key:[guest,fresh,secret][i%3],n:6,team:i%2,hero:heroes[i>>1],west:0,east:0})
  if(!process.env.MIXED_WIRE||i%2)q.set('wire','1')
  const res=await mf.dispatchFetch(origin+'/play?'+q,{headers:{Origin:origin,Upgrade:'websocket'}})
  assert.equal(res.status,101)
  const s=res.webSocket,peer={s,count:0}
  s.accept()
  s.addEventListener('message',e=>{
   const arrival=performance.now()
   const {w:packet,id,echo,serverMs}=JSON.parse(e.data)
   const w=unpack(packet)
   if(measuring){
    if(peer.last!=null){
     gaps.push(arrival-peer.last)
     tickDeltas.push(w.tick-peer.w.tick)
     if(serverMs!=null)serverGaps.push(serverMs-peer.serverMs)
    }
    bytes+=Buffer.byteLength(e.data)
    peer.last=arrival;peer.serverMs=serverMs
   }
   peer.id=id;peer.w=w;peer.count++
   if(measuring&&echo)lags.push(Date.now()-echo)
   peer.echo=echo
  })
  peers.push(peer)
 }
 await sleep(200)
 // Deliver a compressed input history over the real loopback WebSocket.
 // The release must win and the brief secondary press must execute once.
 const source=peers[0],end=Date.now()
 for(let i=0;i<12;i++){
  const stamp=end-(11-i)*33
  source.s.send(JSON.stringify({stamp,a:0,f:i<11?1:0,r:0,alt:i===9,
   taps:[0,0,0,i<9?0:end-66,0]}))
 }
 for(let attempt=0;attempt<40&&source.echo!==end;attempt++)await sleep(25)
 assert.equal(source.echo,end,'last input in burst was lost')
 assert.equal(source.w.players[source.id].alts,1,'secondary action lost or repeated')
 console.log('PASS loopback input burst, release and short secondary press')
 const initialTick=peers[0].w.tick
 measuring=true
 const start=performance.now()
 const interval=setInterval(()=>{
  for(const [i,{s}] of peers.entries())s.send(JSON.stringify({stamp:Date.now(),a:i%2?Math.PI:0,f:Math.abs(peers[i].w.players[peers[i].id].x)>2?1:0,r:0,fire:true,skill:true}))
 },34)
 intervals.push(interval)
 await sleep(Number(process.env.DURATION_MS||10000))
 measuring=false
 const seconds=(performance.now()-start)/1000
 assert.equal(new Set(peers.map(p=>p.id)).size,12)
 assert.ok(peers.every(p=>p.count>=150&&p.w.players.filter(x=>x.human).length===12))
 assert.ok(lags.length>1500)
 lags.sort((a,b)=>a-b)
 const w=peers[0].w
 assert.ok(w.players.some(p=>p.hurt))
 const hz=(w.tick-initialTick)/seconds
 assert.ok(Math.abs(hz-60)<1.5,'simulation drift '+hz)
 assert.ok(tickDeltas.every(d=>d>0),'non-monotonic snapshot tick')
 console.log({deliveryMs:distribution(gaps),serverMs:distribution(serverGaps),ticksPerSnapshot:distribution(tickDeltas),
 snapshotsPerSecond:+(gaps.length/12/seconds).toFixed(2),perClientKiBps:+(bytes/12/seconds/1024).toFixed(2),
 gapsOver75ms:gaps.filter(g=>g>75).length,totalGaps:gaps.length,echoAgeMs:distribution(lags)})
 console.log({seconds,hz,minSnapshots:Math.min(...peers.map(p=>p.count)),simTime:w.time,acks:lags.length,
 medianAckMs:lags[Math.floor(lags.length*.5)],p95AckMs:lags[Math.floor(lags.length*.95)]})
}finally{
 for(const id of intervals)clearInterval(id)
 for(const {s} of peers)s.close()
 await mf.dispose()
}



