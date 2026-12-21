import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import world from '../../Web/world.js'
import * as T from 'three'

const scene=readFileSync('../Web/scene.js','utf8')
const court=readFileSync('../Web/court.js','utf8')
const build=new Function('T','courtSize',[
 scene.slice(scene.indexOf(' let lod='),scene.indexOf(' function texture(')),
 scene.slice(scene.indexOf(' function batch('),scene.indexOf(' const hemi=')),
 'const ashlar=new T.MeshStandardMaterial()',
 court.slice(court.indexOf(' function lancet(')),
 'return {gallery,batch,lancet}'
].join('\n'))

test('Basalt gallery clears both spawn views and batches repeated masonry',()=>{
 const {gallery,batch,lancet}=build(T,world.courtSize)
 const root=new T.Group()
 for(const side of [-1,1])for(const axis of [0,1])gallery(root,side,axis)
 const stone=lancet(0,.48,.71)
 assert.equal(root.children.filter(m=>m.geometry===stone).length,36)
 let tris=0
 for(const obj of root.children){
  const box=new T.Box3().setFromObject(obj,true)
  const values=[...box.min.toArray(),...box.max.toArray()]
  assert.ok(values.every(Number.isFinite))
  // Nothing should project into the central gate on either end wall.
  if(box.min.x>26.3||box.max.x< -26.3)assert.ok(box.min.z>3||box.max.z< -3)
  tris+=(obj.geometry.index??obj.geometry.attributes.position).count/3
 }
 batch(root)
 assert.ok(root.children.length<=20,root.children.length+' batches')
 assert.ok(tris<40000,tris+' triangles')
 console.log('Whole outer gallery',tris,'triangles in',root.children.length,'batches')
})

test('both gate views center the eclipse and the horizon closes at the same texel',()=>{
 const geometry=scene.slice(scene.indexOf(' const skyBands='),scene.indexOf(' const skyMat='))
 const uv=new Function('T','const pi=Math.PI,sin=Math.sin;'+geometry+';return dome.attributes.uv')(T)
 for(let offset=0;offset<uv.count;offset+=97){
  const u=i=>uv.getX(offset+i)
  assert.ok(Math.abs(u(0))<1e-6&&Math.abs(u(96)-2)<1e-6)
  assert.equal(u(24),.5)
  assert.equal(u(72),1.5)
  for(let i=1;i<=96;i++)assert.ok(u(i)>u(i-1))
  assert.ok(Math.abs((u(25)-u(23))*48-3)<.01)
 }
})
