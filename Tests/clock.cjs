'use strict'
const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm')
const source=fs.readFileSync('Web/host.js','utf8')
function clock(end=Infinity){
 let now=0,timer=null,due=0,steps=0
 const publish=[],ticks=[]
 const start=vm.runInNewContext(source.slice(source.indexOf('function startCourtClock'),source.indexOf('export class Court'))+';startCourtClock',{
  Date:{now:()=>now},
  setTimeout(fn,ms){assert.equal(timer,null);timer=fn;due=now+ms;return 1},
  clearTimeout(){timer=null}
 })
 const stop=start(()=>{ticks.push(now);return ++steps>=end},()=>publish.push([now,steps]))
 return {stop,publish,ticks,active:()=>!!timer,pulse(extra=0){
  const fn=timer;timer=null;now=due+extra;fn()
 }}
}
const normal=clock()
for(let i=0;i<3600;i++)normal.pulse()
assert.equal(normal.ticks.length,3600)
assert.deepEqual(normal.publish.at(-1),[60000,3600])
assert.equal(normal.publish.length,1800)
normal.ticks.forEach((t,i)=>assert.equal(t,Math.ceil((i+1)*1000/60)))
normal.stop();assert.ok(!normal.active())
const lag=clock()
lag.pulse(800)
assert.equal(lag.ticks.length,9)
assert.equal(lag.publish.length,1)
lag.pulse()
assert.equal(lag.ticks.length,10)
const jitter=clock()
for(let i=0;i<1000;i++)jitter.pulse([3,7,0,17,0,0,31][i%7])
assert.equal(jitter.ticks.length,Math.floor(jitter.ticks.at(-1)*60/1000))
assert.ok(jitter.publish.every(([time],i)=>!i||time>jitter.publish[i-1][0]))
const final=clock(3)
final.pulse();final.pulse();final.pulse()
assert.deepEqual(final.publish,[[34,2],[50,3]])
assert.ok(!final.active())
console.log('PASS 3600 deadlines, jitter, suspension, immediate final snapshot and cleanup')
