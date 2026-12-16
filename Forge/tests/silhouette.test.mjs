import test from 'node:test'
import assert from 'node:assert/strict'
import {Group,Vector3} from 'three'
import {makeBody,performVael} from '../generated/rig.mjs'

test('Guard covers center, faces the approach and recovers the idle grip',()=>{
 const rig=makeBody(0,new Group())
 const shield=rig.arms[0].hand.children.find(o=>o.isBone)
 function position(guard){
  performVael(rig,{phase:.5,clock:2,speed:0,forward:1,side:0,air:0,jump:0,
   guard,swing:0,pitch:0,impact:0,fall:0})
  rig.body.updateMatrixWorld(true)
  return shield.getWorldPosition(new Vector3())
 }
 const idle=position(0),brace=position(1)
 assert.ok(Math.abs(brace.x)<.2 && brace.x-idle.x>.4)
 assert.ok(brace.y>idle.y+.15 && brace.z>.5)
 assert.ok(shield.getWorldDirection(new Vector3()).z>.95)
 assert.ok(new Vector3(0,1,0).transformDirection(shield.matrixWorld).y>.95)
 assert.ok(position(0).distanceTo(idle)<1e-6)
})

test('running cape follows gravity throughout the cycle',()=>{
 const rig=makeBody(0,new Group())
 for(let i=0;i<=60;i++){
  performVael(rig,{phase:i/60,clock:i/15,speed:3.4,forward:1,side:0,air:0,
   jump:0,guard:0,swing:0,pitch:0,impact:0,fall:0})
  rig.body.updateMatrixWorld(true)
  const down=new Vector3(0,-1,0).transformDirection(rig.tip.matrixWorld)
  assert.ok(down.y<-.6)
 }
})
