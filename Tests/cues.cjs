'use strict'
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const read=name=>fs.readFileSync('Web/'+name+'.js','utf8')
const {heard,courtSound,notes,bells}=vm.runInNewContext(
 [read('world'),read('sound'),read('feedback'),`
 const angle=0,notes=[],bells=[]
 feedback={steps:[]}
 note=(...args)=>notes.push(args)
 ringSound=k=>bells.push(k)
 ;({heard,courtSound,notes,bells})`].join('\n'))
const p={team:0,x:0,y:0,dead:0,h:1,uid:0,vy:0,land:0}
const q={...p,team:1,uid:1,y:-2}
for(const y of [-2.5,-3,-3.5]){
 heard({...q,y},q,p,0,false)
 q.y=y
}
assert.equal(notes.length,1)
assert.equal(notes.pop()[5],-1)
heard({...q,vy:5},q,p,1,false)
heard({...q,land:1},{...q,vy:-5},p,2,false)
assert.equal(notes.length,2)
assert.notEqual(notes[0][0],notes[1][0])
heard({...q,y:12},q,p,3,false)
assert.equal(notes.length,2)
const s={},w={count:[1,0],forge:false,n:5}
const listen=t=>courtSound(w,{...p,dead:1},s,t)
listen(0);listen(170)
w.count=[1,1];listen(200);listen(400)
assert.equal(bells.join(), 'hold')
listen(1100)
w.count=[2,1];listen(1200);listen(2200)
assert.equal(bells.join(),'hold,tie,edge')
console.log('PASS enemy footfalls, pan, jump, landing, teleport suppression and stable objective transitions')
