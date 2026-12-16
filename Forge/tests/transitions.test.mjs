import test from 'node:test'
import assert from 'node:assert/strict'
import {transition} from '../tools/transitions.mjs'

test('transition fixture covers guard entry, running attack and recovery in three directions',()=>{
 for(const side of [0,-1,1]){
  const frames=transition(side,-.3*side)
  assert.equal(frames.length,181)
  assert.equal(frames[0].speed,0)
  assert.ok(frames[24].guard>0&&frames[24].guard<.5)
  assert.ok(frames[90].speed>3.3&&frames[90].guard>.99&&frames[90].swing>.2&&frames[90].swing<.35)
  assert.equal(frames[90].side,side)
  assert.ok(frames[150].guard<.4&&frames[150].swing<.4)
  assert.ok(frames[180].speed<.005&&frames[180].guard<.005&&frames[180].swing===1)
 }
})
