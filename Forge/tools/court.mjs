// Reuse the 5v5 builders without a renderer. Freeze static instances into
// material batches for DCC review. Dynamic light, contact decals and UI stay in game.
import fs from 'node:fs'
import path from 'node:path'
import {execFileSync} from 'node:child_process'
import {createHash} from 'node:crypto'
import {fileURLToPath} from 'node:url'
import * as T from 'three'
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js'
import {GLTFExporter} from 'three/addons/exporters/GLTFExporter.js'
import validator from 'gltf-validator'

const web=fileURLToPath(new URL('../../Web/',import.meta.url))
const read=name=>fs.readFileSync(path.join(web,name))
const hash=b=>createHash('sha256').update(b).digest('hex')
const inputs=['world.js','scene.js','court.js','court.webp']
const hashes=Object.fromEntries(inputs.map(file=>[file,hash(read(file))]))
const [world,scene,court]=inputs.slice(0,3).map(file=>read(file).toString())
function part(s,start,end){
 const a=s.indexOf(start),b=s.indexOf(end,a)
 if(a<0||b<=a)throw Error('Builder boundary changed '+start)
 return s.slice(a,b)
}
const build=new Function('T',[
 world.split('if(typeof module')[0],
 part(scene,' let lod=', ' function texture('),
 part(scene,' function batch(', ' const hemi='),
 'const scene=new T.Scene(),glow=()=>{},contact=()=>{},courtyardShade=()=>{}',
 'function panel(){return new T.Texture()}',
 part(court,' const paving=', ' const atlasImage='),
 "paving.name='Paving';masonry.name='Masonry';dawn.name='Dawn';dusk.name='Dusk'",
 part(court,' const ashlar=', ' // Soft baked'),
 part(court,' function pierDetail(', ' // Bake the sun'),
 court.slice(court.indexOf(' function lancet(')),
 part(scene,' const levels=', ' // Single legible'),
 'level(false,5);return {scene,blocks:courtBlocks(false,5),steps:terraces(false,5)}'
].join('\n'))
const {scene:arena,blocks,steps}=build(T)
arena.updateMatrixWorld(true)
const batches=new Map()
let instances=0,triangles=0
arena.traverse(obj=>{
 if(!obj.isMesh)return
 const mat=obj.material
 if(!batches.has(mat))batches.set(mat,[])
 const count=obj.isInstancedMesh?obj.count:1
 for(let i=0;i<count;i++){
  const transform=new T.Matrix4()
  if(obj.isInstancedMesh)obj.getMatrixAt(i,transform)
  transform.premultiply(obj.matrixWorld)
  const g=obj.geometry.clone().applyMatrix4(transform)
  if(!g.index)g.setIndex(Array.from({length:g.attributes.position.count},(_,k)=>k))
  const uv=g.attributes.uv
  if(mat.map){
   for(let k=0;k<uv.count;k++)uv.setXY(k,uv.getX(k)*mat.map.repeat.x,1-uv.getY(k)*mat.map.repeat.y)
  }else g.deleteAttribute('uv')
  batches.get(mat).push(g)
  instances++
  triangles+=g.index.count/3
 }
})
const out=new T.Scene(),maps=new Map(),tints=new Map()
for(const [mat,parts] of batches){
 const surface=new T.MeshStandardMaterial({color:mat.color,metalness:mat.metalness??0,roughness:mat.roughness??.8})
 if(mat.isMeshBasicMaterial)surface.emissive.copy(mat.color).multiplyScalar(.45)
 surface.name=(mat.map?.name||'MetalStone')+'_'+out.children.length
 if(mat.map){
  const name=mat.map.name
  if(tints.has(name)&&!mat.color.equals(tints.get(name)))throw Error('Conflicting tints on '+name)
  tints.set(name,mat.color)
  maps.set(surface.name,name)
  // FBX cannot represent an RGB multiply node between texture and base color.
  surface.color.setRGB(1,1,1)
 }
 const mesh=new T.Mesh(mergeGeometries(parts),surface)
 mesh.name='Basalt_'+surface.name
 out.add(mesh)
}
const bounds=new T.Box3().setFromObject(out)
if(blocks.length!==18||steps.length!==18||triangles<30000||triangles>150000||
   bounds.min.x> -18||bounds.max.x<18||bounds.max.y<8)throw Error('Unexpected Basalt dimensions')
globalThis.FileReader=class{async readAsArrayBuffer(blob){this.result=await blob.arrayBuffer();this.onloadend?.()}}
const bytes=Buffer.from(await new GLTFExporter().parseAsync(out,{binary:true}))
const end=20+bytes.readUInt32LE(12),json=JSON.parse(bytes.subarray(20,end))
const pad=(buf,value=0)=>Buffer.concat([buf,Buffer.alloc((4-buf.length%4)%4,value)])
let bin=bytes.subarray(end+8)
json.images=[];json.textures=[]
for(const [i,name] of ['Paving','Masonry','Dawn','Dusk'].entries()){
 // Match the two-pixel inset and 512-square tiles used by Web/court.js.
 const crop='format=rgb24,crop=iw/2-4:ih/2-4:iw/2*'+(i%2)+'+2:ih/2*'+(i>>1)+'+2,scale=512:512:flags=lanczos'
 const tint=tints.get(name)
 if(!tint)throw Error('Missing atlas tile '+name)
 const factors=['r','g','b'].map(k=>{
  const v='(if(lte(val,10.31475),val/3294.6,pow((val/255+0.055)/1.055,2.4))*'+tint[k]+')'
  return k+"='round(255*if(lte("+v+",0.0031308),12.92*"+v+",1.055*pow("+v+",1/2.4)-0.055))'"
 }).join(':')
 const encoded=execFileSync('ffmpeg',['-v','error','-i',path.join(web,'court.webp'),'-vf',crop+',lutrgb='+factors,'-frames:v','1','-c:v','png','-f','image2pipe','pipe:1'],{maxBuffer:2**22,windowsHide:true})
 // The atlas is opaque RGB. GLTF defines color space, so omit FFmpeg's
 // optional PNG density and color metadata while preserving critical chunks.
 const chunks=[encoded.subarray(0,8)]
 for(let off=8;off<encoded.length;){
  const next=off+12+encoded.readUInt32BE(off)
  if((encoded[off+4]&32)===0)chunks.push(encoded.subarray(off,next))
  off=next
 }
 const png=Buffer.concat(chunks)
 json.images.push({name,bufferView:json.bufferViews.length,mimeType:'image/png'})
 json.bufferViews.push({buffer:0,byteOffset:bin.length,byteLength:png.length})
 bin=Buffer.concat([bin,pad(png)])
 json.textures.push({source:i})
 for(const mat of json.materials)if(maps.get(mat.name)===name)mat.pbrMetallicRoughness.baseColorTexture={index:i}
}
json.buffers[0].byteLength=bin.length
const header=bytes.subarray(0,20),chunk=bytes.subarray(end,end+8),text=pad(Buffer.from(JSON.stringify(json)),32)
header.writeUInt32LE(28+text.length+bin.length,8);header.writeUInt32LE(text.length,12);chunk.writeUInt32LE(bin.length)
const result=Buffer.concat([header,text,chunk,bin])
const {issues,info}=await validator.validateBytes(result)
if(issues.numErrors||issues.numWarnings||issues.truncated||info.resources.filter(r=>r.image).length!==4){
 console.error(issues.messages.slice(0,4));throw Error('Basalt interchange validation failed')
}
const report={status:'internal-review',hashes,sha256:hash(result),instances,triangles,materials:out.children.length,
 units:'metres',bounds:[bounds.min.toArray(),bounds.max.toArray()],blocks,steps}
if(!process.argv[2])throw Error('Specify a fresh private output directory')
const dest=path.resolve(process.argv[2])
fs.mkdirSync(path.dirname(dest),{recursive:true})
fs.mkdirSync(dest)
fs.writeFileSync(path.join(dest,'Basalt.glb'),result)
fs.writeFileSync(path.join(dest,'Basalt.json'),JSON.stringify(report,null,2))
console.log({instances,triangles,materials:out.children.length,bytes:result.length,bounds:report.bounds,sha256:report.sha256})
