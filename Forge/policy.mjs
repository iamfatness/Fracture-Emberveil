import contract from './contract.json' with {type:'json'}
export function inspect(bytes){
 if(bytes.byteLength>contract.maxBytes)throw Error('Over the 16 MiB review limit')
 const v=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength)
 if(v.byteLength<28||v.getUint32(0,true)!==0x46546c67||v.getUint32(4,true)!==2||v.getUint32(8,true)!==bytes.byteLength||v.getUint32(16,true)!==0x4e4f534a)throw Error('Expected a complete GLB 2.0 file')
 const length=v.getUint32(12,true)
 const j=JSON.parse(new TextDecoder().decode(bytes.subarray(20,20+length)))
 if(j.buffers?.length!==1||j.buffers[0].uri!==undefined||j.images?.some(im=>im.uri!==undefined||im.bufferView===undefined))throw Error('Embed all buffers and textures')
 if(j.extensionsRequired?.length)throw Error('Review requires uncompressed core glTF')
 let triangles=0
 for(let m of j.meshes||[])for(let p of m.primitives){
  if((p.mode??4)!==4||p.attributes.JOINTS_0===undefined||p.attributes.WEIGHTS_0===undefined)throw Error('Expected skinned triangles')
  triangles+=j.accessors[p.indices??p.attributes.POSITION].count/3
 }
 if(!Number.isInteger(triangles)||triangles<1||triangles>contract.maxTriangles)throw Error('Triangle budget failed')
 const joints=new Set(j.skins?.flatMap(s=>s.joints))
 if(joints.size>contract.maxJoints)throw Error('Joint budget failed')
 const names=[...joints].map(i=>j.nodes[i].name),clips=(j.animations||[]).map(a=>a.name)
 for(const k of contract.joints)if(!names.includes(k))throw Error('Missing bone '+k)
 for(const k of contract.clips)if(clips.filter(n=>n===k).length!==1)throw Error('Expected one clip named '+k)
 return {triangles,bones:joints.size,clips,bytes:bytes.byteLength}
}
