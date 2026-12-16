import * as T from 'three'
import {GLTFExporter} from 'three/examples/jsm/exporters/GLTFExporter.js'
import fs from 'node:fs'
import {transition} from './transitions.mjs'
const blended=process.argv.includes('--transitions')
// Isolate the same geometry routines used in Web/build.py, without DOM or a GL context.
const src=fs.readFileSync('../Web/scene.js','utf8')
function section(a,b){let i=src.indexOf(a),j=src.indexOf(b,i);if(i<0||j<0)throw Error('Renderer source changed. Update the fixture adapter.');return src.slice(i,j)}
fs.mkdirSync('generated',{recursive:true})
fs.writeFileSync('generated/rig.mjs',`import * as T from 'three'
${section(' let lod=', ' function texture(')}
const enamel=new T.MeshStandardMaterial({name:'VaelAtlas',roughness:.49,metalness:.19,side:T.DoubleSide})
const sunPlate=enamel
${fs.readFileSync('../Web/world.js','utf8').match(/^const tones=.*$/m)[0]}
const harness=new T.MeshStandardMaterial({name:'Regalia'})
harness.userData.champion=9
const portrait=new T.MeshStandardMaterial({name:'Portrait'})
portrait.userData.champion=7
const championMats={7:portrait,9:harness}
${section(' function championSurface(', ' /*PERFORMANCE*/')}
const brocade=color=>new T.MeshStandardMaterial({color,side:T.DoubleSide})
${section(' function dress(', ' const sunMap=')}
${fs.readFileSync('../Web/face.js','utf8')}
${fs.readFileSync('../Web/vael.js','utf8')}
${fs.readFileSync('../Web/performance.js','utf8').replace('/*CAPTURES*/',fs.readFileSync('../Web/vael-motion.json','utf8'))}
${fs.readFileSync('../Web/rig.js','utf8')}
export {makeBody,performVael}`)
const {makeBody,performVael}=await import('../generated/rig.mjs')
if(process.argv.includes('--cass')){
 const {exportSera}=await import('./sera.mjs')
 await exportSera(makeBody(7,new T.Group(),7),'Cass')
 process.exit(0)
}
if(process.argv.includes('--sera')){
 const {exportSera}=await import('./sera.mjs')
 await exportSera(makeBody(2,new T.Group(),2))
 process.exit(0)
}
// Maintain the pinned unarmed Vael export for existing animation comparisons.
const model=makeBody(0,new T.Group(),0,false),{body,pelvis,torso,head,cape,tip,locks,hips,arms}=model
body.name='Vael'
for(const [name,b] of Object.entries({pelvis,torso,head,cape,tip,locks}))b.name=name
for(let i=0;i<2;i++)for(const [name,b] of Object.entries({...hips[i],...arms[i]}))b.name=name+(i?'_L':'_R')
arms[0].hand.children.find(o=>o.isBone).name='shield'
let bones=[]
body.traverse(b=>{if(b.isBone)bones.push(b);if(b.isSkinnedMesh){b.name='Plate_'+b.id
const a=b.geometry.attributes.normal
const {skinIndex,skinWeight}=b.geometry.attributes; for(let i=0;i<skinIndex.array.length;i++)if(skinWeight.array[i]===0)skinIndex.array[i]=0; if(b.material.name!=="VaelAtlas")b.geometry.deleteAttribute("uv")
for(let i=0;i<a.count;i++)if(Math.hypot(a.getX(i),a.getY(i),a.getZ(i))<.001)a.setXYZ(i,0,1,0)
b.geometry.normalizeNormals()}})
function clip(name,duration,samples){
 let count=samples?samples.length-1:Math.round(duration*30),times=[],values=bones.map(()=>[]),height=[],face=Object.values(head.userData.expression),positions=face.map(()=>[])
 for(let i=0;i<=count;i++){
  let u=i/count
  times.push(u*duration)
  performVael(model,samples?.[i]??{clock:u*4,phase:u,speed:name==='Run'?3.4:name==='Walk'?1.2:0,forward:1,side:0,air:name==='Jump'?Math.min(1,Math.sin(Math.PI*u)*4):0,jump:u,guard:name==='Guard'?Math.sin(Math.PI*u)**2:0,swing:name==='Sweep'?u:0,pitch:0,impact:0,fall:0})
  face.forEach((b,k)=>positions[k].push(...b.position.toArray()))
  height.push(0,pelvis.position.y,0)
  bones.forEach((b,k)=>values[k].push(...b.quaternion.toArray()))
 }
 return new T.AnimationClip(name,duration,[new T.VectorKeyframeTrack('pelvis.position',times,height),...face.map((b,i)=>new T.VectorKeyframeTrack(b.name+'.position',times,positions[i])),...bones.map((b,i)=>new T.QuaternionKeyframeTrack(b.name+'.quaternion',times,values[i]))])
}
const rest=bones.map(b=>b.quaternion.clone())
const animations=blended?[
 clip('Forward',3,transition(0,0)),clip('Left',3,transition(-1,.3)),clip('Right',3,transition(1,-.3))
]:[clip('Idle',4),clip('Walk',1.1),clip('Run',.75),clip('Jump',.7),clip('Guard',1.6),clip('Sweep',.56)]
bones.forEach((b,i)=>b.quaternion.copy(rest[i]))
pelvis.position.y=.942
// Expression tracks already reference the facial bones. Do not also export
// Three.js object graphs with random UUIDs as custom properties on the head.
delete head.userData.expression
globalThis.FileReader=class{async readAsArrayBuffer(blob){this.result=await blob.arrayBuffer();this.onloadend?.()}}
const bytes=Buffer.from(await new GLTFExporter().parseAsync(body,{binary:true,animations,trs:true}))
const end=20+bytes.readUInt32LE(12),json=JSON.parse(bytes.subarray(20,end)),jpg=fs.readFileSync('assets/vael-sun.jpg')
const pad=(b,n)=>Buffer.concat([b,Buffer.alloc((4-b.length%4)%4,n)])
const binary=Buffer.concat([bytes.subarray(end+8),pad(jpg,0)])
json.images=[{bufferView:json.bufferViews.length,mimeType:'image/jpeg'}]
json.bufferViews.push({buffer:0,byteOffset:bytes.length-end-8,byteLength:jpg.length})
json.buffers[0].byteLength=binary.length
json.textures=[{source:0}]
json.materials.find(m=>m.name==='VaelAtlas').pbrMetallicRoughness.baseColorTexture={index:0}
for(const m of json.meshes)for(const p of m.primitives){
 if(json.materials[p.material].name!=='VaelAtlas')delete p.attributes.TEXCOORD_0
}
// Interchange UV origin differs from the runtime texture loader.
for(let m of json.meshes)for(let p of m.primitives)if(p.attributes.TEXCOORD_0!==undefined){
 let acc=json.accessors[p.attributes.TEXCOORD_0],v=json.bufferViews[acc.bufferView]
 delete acc.min;delete acc.max
 for(let i=0;i<acc.count;i++){let off=(v.byteOffset||0)+(acc.byteOffset||0)+i*(v.byteStride||8)+4;binary.writeFloatLE(1-binary.readFloatLE(off),off)}
}
json.scenes[0].nodes=json.nodes.pop().children
json.nodes.forEach(n=>{if(n.skin!==undefined)n.skin=0});json.skins=json.skins.slice(0,1)
const j=pad(Buffer.from(JSON.stringify(json)),32),headbuf=Buffer.from(bytes.subarray(0,20)),chunk=Buffer.from(bytes.subarray(end,end+8))
headbuf.writeUInt32LE(28+j.length+binary.length,8);headbuf.writeUInt32LE(j.length,12);chunk.writeUInt32LE(binary.length)
fs.writeFileSync(blended?'generated/transitions.glb':'generated/vael.glb',Buffer.concat([headbuf,j,chunk,binary]))
