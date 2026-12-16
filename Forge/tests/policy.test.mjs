import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {inspect} from '../policy.mjs'
let b=readFileSync('generated/vael.glb')
test('Vael rig',()=>assert.equal(inspect(b).bones,28))
test('truncation',()=>assert.throws(()=>inspect(b.subarray(0,600)),/complete/))
for(let [label,edit,re] of [
 ['clip',j=>j.animations.pop(),/clip/],
 ['attachment',j=>j.nodes.find(n=>n.name==='shield').name='unknown',/bone/],
 ['external',j=>j.images[0].uri='other.jpg',/Embed/],
 ['triangles',j=>j.accessors[j.meshes[0].primitives[0].indices].count=400000,/Triangle/]
])test(label,()=>{
 let json=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)));edit(json)
 let str=JSON.stringify(json),f=Buffer.from(b);f.writeUInt32LE(Buffer.byteLength(str),12);f.write(str,20)
 assert.throws(()=>inspect(f),re)
})
