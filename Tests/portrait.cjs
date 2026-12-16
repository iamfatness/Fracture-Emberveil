'use strict'
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const src=fs.readFileSync('Web/scene.js','utf8')
const ui={},queue=new Map(),samples=[]
let index=0,time=0,draws=0
const document={querySelector:name=>ui[name]??={value:0}}
const environment={
 document,performance:{now:()=>time},pi:Math.PI,
 requestAnimationFrame:cb=>{queue.set(++index,cb);return index},
 cancelAnimationFrame:id=>queue.delete(id),
 renderer:{shadowMap:{},setSize(){},info:{reset(){}},render(){draws++}},
 performVael:(rig,pose)=>samples.push([pose.clock,pose.guard]),
 preset:null
}
const start=src.indexOf("const dialog=document.querySelector('#portrait')")
const end=src.indexOf('// Per-hero attack poses',start)
assert.ok(start>0 && end>start)
vm.runInNewContext(src.slice(start,end)+
 ';stage={};lens={position:{set(){}},lookAt(){}};portraitRig={body:{rotation:{}}}',environment)
const dialog=ui['#portrait']
dialog.showModal=()=>dialog.open=true
dialog.close=()=>{dialog.open=false;dialog.onclose()}
ui['#preview'].getContext=()=>({drawImage(){}})
function step(){
 assert.equal(queue.size,1)
 const [id,cb]=queue.entries().next().value
 queue.delete(id)
 cb(time+=16)
}
ui['#inspect'].onclick();step();step()
ui['#freeze'].onclick();step()
assert.equal(queue.size,0)
ui['#spin'].oninput();ui['#distance'].onclick();environment.refreshPortrait()
step()
assert.deepEqual(samples.at(-1),samples.at(-2))
assert.equal(queue.size,0)
ui['#pose'].value='Guard';ui['#pose'].onchange();step()
assert.ok(samples.at(-1)[1]>.7)
assert.equal(queue.size,0)
ui['#freeze'].onclick();step();step()
assert.ok(samples.at(-1)[0]>samples.at(-2)[0])
ui['#leave'].onclick();environment.refreshPortrait()
assert.equal(queue.size,0)
ui['#inspect'].onclick();step()
assert.equal(draws,8)
console.log('PASS paused portrait sleeps, coalesces updates, resumes and reopens')
