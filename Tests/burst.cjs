'use strict'
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const read=name=>fs.readFileSync('Web/'+name+'.js','utf8')
const source=read('world')+'\n'+read('wire')+'\n'+read('host').replace('export default','const worker=').replace('export class Court','class Court')
let now=1000,due,timer,peer
const applied=[],packets=[]
class WebSocketPair{
 constructor(){
  this.client={}
  const listeners={}
  peer=this.server={
   accept(){},
   addEventListener(k,fn){listeners[k]=fn},
   send(data){packets.push(JSON.parse(data))},
   close(){listeners.close()},
   receive(data){listeners.message({data})}
  }
 }
}
const env={URL,WebSocketPair,Response:class{},crypto,Date:{now:()=>now},
 setTimeout(fn,ms){timer=fn;due=now+ms;return 1},clearTimeout(){timer=null},
 record(inputs){applied.push(structuredClone(inputs))}}
const Court=vm.runInNewContext(source+'\nconst run=step;step=(w,inputs,dt)=>{record(inputs);run(w,inputs,dt)};Court',env)
function advance(){
 now=due
 const fn=timer
 timer=null
 fn()
}
function send(stamp,fields={}){
 peer.receive(JSON.stringify({stamp,a:0,f:0,r:0,...fields}))
}
async function test(){
 const host=new Court()
 await host.fetch({url:'https://test.invalid/play?n=5&hero=0&team=0'})
 const html=fs.readFileSync('Web/index.html','utf8')
 const client=vm.createContext({})
 vm.runInContext(html.slice(html.indexOf('const recentPresses='),html.indexOf('function clearInput()')),client)
 function packet(stamp,down=false){
  client.jumpTap=client.fireTap=client.abilityTap=client.altTap=client.ultTap=down
  const message=client.inputPacket({a:Math.PI,f:0,r:0,pitch:Math.PI/3,block:true,jump:down,fire:down,skill:down,alt:down,ultimate:down},stamp)
  assert.ok(message.length<=260)
  return message
 }
 const id=host.peers.get(peer)
 assert.equal(id,0)
 // Four hundred milliseconds of queued 30 Hz inputs arrive together.
 for(let i=1;i<12;i++)send(i,{f:1,fire:true,alt:i===2})
 send(12,{f:0,a:1,fire:false})
 advance();advance()
 assert.equal(applied[0][id].alt,true)
 assert.equal(applied[1][id].alt,false)
 assert.equal(applied[1][id].stamp,12,'key release lost behind older held inputs')
 assert.equal(applied[1][id].f,0)
 assert.equal(applied[1][id].a,1)
 assert.equal(packets.at(-1).echo,12)
 advance()
 assert.equal(applied.at(-1)[id].fire,false)
 // Continuous sender cannot leave the server processing an unbounded queue.
 for(let i=13;i<=1012;i++)send(i,{r:-1})
 advance();advance()
 assert.equal(applied.at(-1)[id].stamp,1012)
 for(let i=0;i<30;i++)advance()
 assert.equal(applied.at(-1)[id].r,0)
 // One-shot input in the middle of a burst survives coalescing, then
 // disappears next tick even when the client repeats all five timestamps.
 for(let i=0;i<12;i++)peer.receive(packet(2000+i*33,i===9))
 advance()
 for(const key of ['jump','fire','skill','alt','ultimate'])assert.equal(applied.at(-1)[id][key],true,key)
 peer.receive(packet(2400))
 advance();advance()
 for(const key of ['jump','fire','skill','alt','ultimate'])assert.equal(applied.at(-1)[id][key],false,key)
 assert.deepEqual(JSON.parse(packet(2500)).taps,[0,0,0,0,0])
 send(3000,{taps:[2900,2900,2900,2799,3001]})
 advance();advance()
 assert.ok(!applied.at(-1)[id].alt&&!applied.at(-1)[id].ultimate)
 send(3010,{r:1,block:true})
 advance()
 assert.equal(applied.at(-1)[id].r,1)
 assert.equal(applied.at(-1)[id].block,true)
 send(3009,{r:-1})
 advance()
 assert.equal(applied.at(-1)[id].stamp,3010)
 for(let i=3011;i<3030;i++)send(i,{r:0})
 peer.close()
 assert.equal(timer,null)
 assert.equal(host.inputs[id],undefined)
 console.log('PASS burst release, single activation, latest direction, expiry and disconnect')
}
test().catch(err=>{console.error(err);process.exitCode=1})
