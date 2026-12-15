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
