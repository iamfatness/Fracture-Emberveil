import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync,mkdtempSync,unlinkSync,rmdirSync,existsSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import * as T from 'three'

// Build the actual hand hierarchy without a DOM. Ignore only the atlas material assignment.
function makeHand(){
 const source=readFileSync('../Web/scene.js','utf8')
 function section(start,end){
  const a=source.indexOf(start),b=source.indexOf(end,a)
  assert.ok(a>=0&&b>a)
  return source.slice(a,b)
 }
 return new Function('T',[
  section(' let lod=', ' function texture('),
  section(' function batch(', ' const hemi='),
  'const hands=new T.Scene(),dress=m=>m,sunSurface=m=>m',
  section(' const wrist=group(hands)', ' let focus=group(hands)'),
  'return {wrist,digits,fingers,articulate}'
 ].join('\n'))(T)
}

test('the thumb has two linked sections and every other finger has three',()=>{
 const {digits,wrist}=makeHand()
 assert.deepEqual(digits.map(a=>a.length),[2,3,3,3,3])
 for(const chain of digits)for(const [i,node] of chain.entries()){
  assert.equal(node.parent,i?chain[i-1]:wrist)
  const pieces=node.children.filter(o=>o.isMesh)
  assert.equal(pieces.length,1)
  const geometry=pieces[0].geometry
  assert.ok(geometry.attributes.position.array.every(Number.isFinite))
  assert.equal(geometry.attributes.position.count,geometry.attributes.color.count)
  assert.ok(geometry.index.array.every(i=>i<geometry.attributes.position.count))
 }
})

test('grip and release unfold the knuckles and fingertips without moving their sockets',()=>{
 const {digits,wrist,fingers,articulate}=makeHand()
 const origins=digits.flat().map(o=>o.position.clone())
 function pose(pulse){
  wrist.rotation.set(-.71-pulse*.58,.28,-.48+pulse*.31)
  wrist.position.set(.351,-.291,-.486)
  fingers.forEach(f=>f.rotation.x=-.63+pulse*.46)
  articulate(pulse)
  wrist.updateMatrixWorld(true)
  digits.flat().forEach((bone,i)=>{
   assert.ok(bone.matrixWorld.elements.every(Number.isFinite))
   assert.ok(bone.position.equals(origins[i]))
  })
  return digits.map(group=>group.at(-1).rotation.x)
 }
 const rest=pose(0)
 for(let i=0;i<=60;i++)pose(i/60)
 const release=pose(1)
 assert.ok(release.every((value,i)=>value>rest[i]+.2))
 assert.deepEqual(pose(0),rest)
})

test('the Unreal glove bake preserves bind pose, joint length and rigid weights',()=>{
 const dir=mkdtempSync(join(tmpdir(),'vael-hand-'))
 const path=join(dir,'hand.json')
 try{
  execFileSync(process.execPath,['tools/gauntlet.mjs',path,'--rig'])
  const {normals,names,parents,weights,vertices,frames,bind}=JSON.parse(readFileSync(path,'utf8'))
  assert.equal(names.length,15)
  assert.equal(new Set(names).size,15)
  assert.deepEqual(parents,[-1,0,1,0,3,4,0,6,7,0,9,10,0,12,13])
  assert.equal(normals.length,vertices.length)
  assert.ok(normals.every(n=>Math.abs(Math.hypot(...n)-1)<1e-5))
  assert.equal(weights.length,vertices.length)
  assert.deepEqual(new Set(weights),new Set(names.keys()))
  assert.equal(frames.length,31)
  const position=m=>new T.Vector3().setFromMatrixPosition(new T.Matrix4().fromArray(m))
  for(const [index,pose] of frames.entries()){
   assert.equal(pose.length,names.length)
   assert.deepEqual(pose[0],bind[0])
   for(let i=1;i<pose.length;i++){
    const parent=parents[i]
    const length=matrices=>position(matrices[i]).distanceTo(position(matrices[parent]))
    assert.ok(pose[i].every(Number.isFinite))
    assert.ok(Math.abs(length(pose)-length(bind))<1e-6)
    if(index===15)assert.ok(pose[i].every((v,k)=>Math.abs(v-bind[i][k])<1e-6))
   }
  }
  for(const tip of [2,5,8,11,14]){
   assert.ok(position(frames[0][tip]).distanceTo(position(frames[30][tip]))>.015)
  }
 }finally{
  if(existsSync(path))unlinkSync(path)
  rmdirSync(dir)
 }
})
