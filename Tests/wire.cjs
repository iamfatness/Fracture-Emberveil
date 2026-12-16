'use strict'
const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm')
const api=vm.runInNewContext(['world','wire'].map(n=>fs.readFileSync('Web/'+n+'.js','utf8')).join('\n')+
 ';({match,join,step,encodeWorld,decodeWorld})')
let snapshots=0,raw=0,packed=0
for(const n of [3,5,6])for(const forge of [false,true]){
 const w=api.match(n,forge,[1,2])
 api.join(w,0,0)
 w.roundId='test';w.players[1].future={id:7,air:4.58228}
 for(let i=0;i<1800;i++){
  api.step(w,{0:{a:0,f:i<240?1:0,r:0,fire:true,skill:true}},1/60)
  if(i%12)continue
  const old=api.encodeWorld(w,false),next=api.encodeWorld(w,true)
  const world=JSON.parse(old)
  assert.equal(api.decodeWorld(world),world)
  assert.deepEqual(structuredClone(api.decodeWorld(JSON.parse(next))),world)
  raw+=old.length;packed+=next.length;snapshots++
 }
}
assert.ok(packed<raw*.65)
console.log('PASS',snapshots,'independent snapshot round trips with',Math.round((1-packed/raw)*100)+'% fewer JSON characters')
