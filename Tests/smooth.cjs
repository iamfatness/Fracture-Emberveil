'use strict'
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const source=fs.readFileSync('Web/predict.js','utf8')
const {acceptRemote,remotePair,sampleRemote,resetPrediction}=vm.runInNewContext(source+
 ';({acceptRemote,remotePair,sampleRemote,resetPrediction})',{dist:(a,b)=>Math.hypot(a.x-b.x,a.y-b.y)})
const frame=tick=>({tick,players:[{x:tick*.05,y:0,lift:0,dead:false,a:0,h:2,hp:100-tick}]})
function test(hz,pattern){
 resetPrediction()
 let next=0,latest,last=0,old=0,maxLag=0
 const before=[],after=[]
 for(let i=0;i<hz*10;i++){
  const now=i*1000/hz
  while(now>=next*1000/60+pattern[next/2%pattern.length]){
   latest=frame(next)
   acceptRemote(latest,now)
   next+=2
  }
  if(!latest)continue
  const player={...latest.players[0]},prev=old
  old+=(player.x-old)*(1-Math.exp(-28/hz))
  sampleRemote(player,0,remotePair(now))
  assert.equal(player.hp,latest.players[0].hp)
  assert.ok(player.x>=last-1e-8&&player.x<=latest.players[0].x+1e-8)
  if(i>hz){
   before.push(Math.abs((old-prev)*hz-3))
   after.push(Math.abs((player.x-last)*hz-3))
   maxLag=Math.max(maxLag,now-player.x*1000/3)
  }
  last=player.x
 }
 const p95=a=>a.sort((a,b)=>a-b)[Math.floor(.95*a.length)]
 console.log(hz,'Hz, P95 absolute speed error (m/s)',p95(before).toFixed(3),'to',p95(after).toFixed(3),'maximum age',maxLag.toFixed(1),'ms')
 assert.ok(p95(after)<p95(before)*.25)
 assert.ok(maxLag<90)
}
for(const hz of [60,144,240])for(const pattern of [[0],[8,0,19,5,14]])test(hz,pattern)
resetPrediction()
const a=frame(0),b=frame(2)
a.players[0].a=3.12;b.players[0].a=-3.12
acceptRemote(a,0);acceptRemote(b,100/3)
const pair=remotePair(200/3),q={...b.players[0]}
sampleRemote(q,0,pair)
assert.ok(Math.abs(q.a-Math.PI)<.001)
assert.equal(b.players[0].x,.1)
for(const change of [{h:3},{dead:true},{x:9}]){
 const current={...b.players[0],...change},expected={...current}
 sampleRemote(current,0,pair)
 assert.deepEqual(current,expected)
}
assert.equal(remotePair(300),null)
acceptRemote(frame(20),333)
assert.equal(remotePair(334),null)
console.log('PASS yaw wrap, death, swaps, teleport, stalled stream, untouched server state')
const stats=vm.runInNewContext(source+';({recordDelivery,deliveryStats,resetPrediction})')
for(let i=0;i<=90;i++)stats.recordDelivery(i*2,1e12+Math.round(i*100/3),Math.round(i*100/3))
assert.equal(stats.deliveryStats(3010),'SIM 60.0 Hz  NET 30.0 Hz  P95 34 ms')
assert.equal(stats.deliveryStats(3250),'Waiting for server')
stats.resetPrediction()
assert.match(stats.deliveryStats(3260),/Measuring/)
// A suspended transport can release more packets than the history holds in
// one render frame. Never run a negative interpolation fraction or stay behind.
resetPrediction()
acceptRemote(frame(0),0)
for(let i=2;i<=32;i+=2)acceptRemote(frame(i),550+i*.01)
const burst=remotePair(551)
assert.ok(burst&&burst.t>=0&&burst.t<=1,'backlog outside interpolation interval')
const actor={...frame(32).players[0]}
sampleRemote(actor,0,burst)
assert.ok(actor.x>=frame(28).players[0].x&&actor.x<=frame(32).players[0].x)
for(const hz of [60,144,240]){
 resetPrediction()
 let packet=0,last=0,latest
 for(let i=0;i<hz*5;i++){
  const now=i*1000/hz
  if(now<1500||now>=1941){
   while(packet*1000/60<=now){
    latest=frame(packet)
    acceptRemote(latest,now)
    packet+=2
   }
  }
  const pair=remotePair(now)
  const player={...latest.players[0]}
  if(pair)assert.ok(pair.t>=0&&pair.t<=1)
  sampleRemote(player,0,pair)
  assert.ok(player.x>=last-1e-8)
  if(now>2000)assert.ok(now-player.x*1000/3<90,'stale backlog persisted')
  last=player.x
 }
}
console.log('PASS recovered from a 441 ms delivery gap at 60, 144 and 240 Hz')
