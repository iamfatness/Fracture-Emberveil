import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {makeBody,performVael} from '../generated/rig.mjs'
import {Group} from 'three'
const takes=JSON.parse(readFileSync('../Web/vael-motion.json'))
test('captured motion provenance and seam closure',()=>{
 for(const [name,t] of Object.entries(takes)){
  assert.equal(createHash('sha256').update(readFileSync('motion/'+t.source+'.bvh')).digest('hex'),t.sha256)
  assert.ok(t.samples.every(row=>row.length===15 && row.every(Number.isFinite)))
  if(['idle','walk','run'].includes(name))assert.deepEqual(t.samples[0],t.samples.at(-1))
 }
})
test('mixed guard, cast, strafing and airborne poses stay finite and preserve grip',()=>{
 const rig=makeBody(0,new Group()),shield=rig.arms[0].hand.children.find(o=>o.isBone)
 const origin=shield.position.clone()
 for(let i=0;i<=120;i++){
  let u=i/120
  performVael(rig,{phase:u,clock:u*4,speed:3.4*u,forward:Math.cos(i),side:Math.sin(i),air:Math.sin(u*Math.PI),jump:u,guard:u,swing:u,pitch:u-.5,impact:0,fall:0})
  rig.body.updateMatrixWorld(true)
  rig.body.traverse(b=>{if(b.isBone)assert.ok(b.matrixWorld.elements.every(Number.isFinite))})
  assert.ok(shield.position.equals(origin))
 }
})
test('Vael bends at elbows and knees while armor stays rigid',()=>{
 const {body}=makeBody(0,new Group())
 const joints=new Set()
 body.traverse(o=>{
  if(!o.isSkinnedMesh)return
  const {skinWeight:w,skinIndex:i}=o.geometry.attributes
  for(let k=0;k<w.count;k++){
   assert.ok(Math.abs(w.getX(k)+w.getY(k)-1)<1e-5)
   if(w.getY(k)>0)joints.add(i.getY(k))
  }
 })
 assert.ok(joints.size>=9)
})
test('sweep extends then recovers, landing compresses and guard absorbs impact',()=>{
 const rig=makeBody(0,new Group())
 function pose(extra){
  performVael(rig,{phase:0,clock:0,speed:0,forward:1,side:0,air:0,jump:0,guard:0,swing:0,pitch:0,impact:0,fall:0,...extra})
  return [rig.arms[1].shoulder.rotation.x,rig.arms[0].shoulder.rotation.x,rig.hips[0].knee.rotation.x]
 }
 const idle=pose({})
 assert.ok(pose({swing:.25})[0]<idle[0]-.5)
 assert.deepEqual(pose({swing:1}),idle)
 assert.ok(pose({landing:1})[2]>idle[2])
 assert.ok(pose({guard:1,impact:1})[1]>pose({guard:1})[1])
})
test('portrait expressions close eyelids, open the jaw and remain per actor',()=>{
 const a=makeBody(0,new Group()),b=makeBody(0,new Group())
 const controls=a.head.userData.expression
 const state={clock:1.2,phase:0,speed:0,forward:1,side:0,air:0,jump:0,guard:0,swing:0,pitch:0,impact:0,fall:0}
 performVael(a,state)
 assert.ok(controls.lid_L.position.y<controls.lid_L.userData.rest.y-.005)
 assert.ok(controls.lower_L.position.y>controls.lower_L.userData.rest.y+.005)
 performVael(a,{...state,clock:2,swing:.25})
 assert.ok(controls.jaw.rotation.x>.09)
 assert.equal(b.head.userData.expression.jaw.rotation.x,0)
 assert.ok(controls.lid_R.position.y<controls.lid_R.userData.rest.y)
 performVael(a,{...state,clock:2})
 assert.equal(controls.lid_R.position.y,controls.lid_R.userData.rest.y)
 performVael(b,{...state,facial:false,swing:.25})
 assert.equal(b.head.userData.expression.jaw.rotation.x,0)
})
test('GLB keeps the six facial performances without serializing live rig objects',()=>{
 const bytes=readFileSync('generated/vael.glb')
 const asset=JSON.parse(bytes.subarray(20,20+bytes.readUInt32LE(12)))
 assert.equal(asset.nodes.find(n=>n.name==='head').extras?.expression,undefined)
 assert.deepEqual(asset.animations.map(a=>a.name),['Idle','Walk','Run','Jump','Guard','Sweep'])
 for(const clip of asset.animations){
  const tracks=new Set(clip.channels.map(({target:t})=>asset.nodes[t.node].name+'.'+t.path))
  for(const bone of ['jaw','brow_L','brow_R','lid_L','lid_R','lower_L','lower_R','smile_L','smile_R']){
   assert.ok(tracks.has(bone+'.rotation'),clip.name+' '+bone)
   assert.ok(tracks.has(bone+'.translation'),clip.name+' '+bone)
  }
 }
})
