import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import * as T from 'three'

const scene=readFileSync('../Web/scene.js','utf8')
const court=readFileSync('../Web/court.js','utf8')
const build=new Function('T',[
 scene.slice(scene.indexOf(' let lod='),scene.indexOf(' function texture(')),
 scene.slice(scene.indexOf(' function batch('),scene.indexOf(' const hemi=')),
 'const ashlar=new T.MeshStandardMaterial()',
 court.slice(court.indexOf(' function lancet(')),
 'return {gallery,batch,lancet}'
].join('\n'))

test('Basalt gallery clears both spawn views and batches repeated masonry',()=>{
 const {gallery,batch,lancet}=build(T)
 const root=new T.Group()
 for(const side of [-1,1])for(const axis of [0,1])gallery(root,side,axis)
 const stone=lancet(0,.48,.71)
 assert.equal(root.children.filter(m=>m.geometry===stone).length,24)
 let tris=0
 for(const obj of root.children){
  const box=new T.Box3().setFromObject(obj,true)
  const values=[...box.min.toArray(),...box.max.toArray()]
  assert.ok(values.every(Number.isFinite))
  // Nothing should project into the central gate on either end wall.
  if(box.min.x>17.9||box.max.x< -17.9)assert.ok(box.min.z>3||box.max.z< -3)
  tris+=(obj.geometry.index??obj.geometry.attributes.position).count/3
 }
 batch(root)
 assert.ok(root.children.length<=20,root.children.length+' batches')
 assert.ok(tris<40000,tris+' triangles')
 console.log('Whole outer gallery',tris,'triangles in',root.children.length,'batches')
})
