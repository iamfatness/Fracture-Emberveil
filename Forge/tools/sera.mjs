import * as T from 'three'
import {GLTFExporter} from 'three/examples/jsm/exporters/GLTFExporter.js'
import fs from 'node:fs'

export async function exportSera({body,pelvis,torso,head,cape,tip,locks,hips,arms},name="Sera"){
 for(const [name,b] of Object.entries({pelvis,torso,head,cape,tip,locks}))b.name=name
 for(let i=0;i<2;i++)for(const [name,b] of Object.entries({...hips[i],...arms[i]}))b.name=name+(i?'_L':'_R')
 // The staff occupies the same accessory joint on the shared review rig.
 if(name==='Sera')arms[0].hand.children.find(o=>o.isBone).name='shield'
 body.name=name
 body.traverse(o=>{
  if(!o.isSkinnedMesh)return
  const {normal,uv,skinIndex,skinWeight}=o.geometry.attributes
  for(let i=0;i<skinIndex.array.length;i++)if(!skinWeight.array[i])skinIndex.array[i]=0
  for(let i=0;i<normal.count;i++){
   if(Math.hypot(normal.getX(i),normal.getY(i),normal.getZ(i))<.001)normal.setXYZ(i,0,1,0)
   if(o.material.name==='VaelAtlas')uv.setY(i,1-uv.getY(i))
   else if(o.material.name==='Portrait'||o.material.name==='Regalia'){
    // Reserve zero for plain vertex colors. Offset U distinguishes the sheets.
    uv.setXY(i,uv.getX(i)+(o.material.name==='Portrait'?1:2),1-uv.getY(i))
   }else uv.setXY(i,0,0)
  }
  o.geometry.deleteAttribute('tangent')
  o.normalizeSkinWeights()
 })
 globalThis.FileReader=class{async readAsArrayBuffer(blob){this.result=await blob.arrayBuffer();this.onloadend?.()}}
 const bytes=Buffer.from(await new GLTFExporter().parseAsync(body,{binary:true,trs:true}))
 fs.writeFileSync('generated/'+name.toLowerCase()+'.glb',bytes)
}
