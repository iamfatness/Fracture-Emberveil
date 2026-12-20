const assert=require('node:assert/strict')
const fs=require('node:fs')
const vm=require('node:vm')
const read=name=>fs.readFileSync(__dirname+'/../Web/'+name+'.js','utf8')
const {networkSession,match,step}=vm.runInNewContext(read('world')+read('network')+';({networkSession,match,step})')
const forward={a:0,f:1,r:0,pitch:0}
for(const forge of [true,false]){
 const w=match(3,forge),net=networkSession()
 w.players.forEach(p=>p.human=true)
 net.receive(w,0,0,0)
 const before=JSON.stringify(w)
 net.advance(w,0,forward,1/60,16)
 assert.ok(net.pose.x>w.players[0].x)
 assert.equal(JSON.stringify(w),before)
 const seq=net.send(16)
 step(w,{0:forward},1/60)
 assert.equal(net.pose.x,w.players[0].x)
 net.advance(w,0,forward,1/60,32)
 const pending=net.pose.x
 net.receive(w,0,seq,66)
 assert.equal(net.pose.x,pending)
 net.receive(w,0,seq,116)
 assert.equal(net.report().inputAckMs.samples,1)
 assert.equal(net.report().inputAckMs.p95,50)
 assert.equal(net.report().snapshotGapMs.p50,50)
 net.advance(w,0,forward,.2,220)
 assert.ok(net.pose.x-w.players[0].x<=3.4*.15)
 net.advance(w,0,forward,.05,400)
 assert.equal(net.pose,null)
 net.receive(w,0,seq,410)
 assert.equal(net.pose.x,w.players[0].x)
 w.players[0].dead=2
 net.receive(w,0,seq,460)
 net.advance(w,0,forward,.05,480)
 assert.equal(net.pose.x,w.players[0].x)
}
const w=match(3)
w.players.forEach(p=>{p.human=true;p.dead=10})
for(let i=0;i<3;i++){
 Object.assign(w.players[i],{dead:0,x:i-1,y:0})
 step(w,{},1/60)
}
assert.equal(w.contestedTicks,2)
assert.equal(w.tiedTicks,1)
console.log('PASS prediction, replay, stalls, death, acknowledgement timing and occupancy')

// Exercise the real Worker socket handlers with a controlled interval and clock.
async function workerTest(){
 let tick,now=1000
 const context={
  URL,Date:{now:()=>now},setInterval(fn){tick=fn},clearInterval(){},
  Response:class {constructor(_,opts){return opts.webSocket}},
  WebSocketPair:class {constructor(){
   const listeners={}
   const peer={accept(){},addEventListener(k,fn){listeners[k]=fn},
    send(data){peer.state=JSON.parse(data)},
    input(seq){listeners.message({data:JSON.stringify({...forward,seq,x:999,hp:999})})},
    close(){listeners.close()}}
   return {client:peer,server:peer}
  }}
 }
 const Court=vm.runInNewContext(read('world')+read('host').replace('export default','const worker=').replace('export class','class')+';Court',context)
 const court=new Court()
 const join=team=>court.fetch({url:'https://test.invalid/play?n=3&hero=0&team='+team})
 const a=await join(0),b=await join(1)
 a.input(4);b.input(8);tick()
 assert.equal(a.state.ack,4)
 assert.equal(b.state.ack,8)
 assert.equal(a.state.w.tick,3)
 assert.ok(a.state.w.players[a.state.id].hp<999)
 assert.deepEqual(a.state.w,b.state.w)
 now+=50;a.input(3);b.input(-1);tick()
 assert.equal(a.state.ack,4)
 assert.equal(b.state.ack,8)
 a.close()
 const c=await join(0)
 now+=50;a.input(99);c.input(1);tick()
 assert.equal(c.state.ack,1)
 console.log('PASS per-peer acknowledgements, stale input rejection and slot reuse')
}
workerTest().catch(error=>{console.error(error);process.exitCode=1})
