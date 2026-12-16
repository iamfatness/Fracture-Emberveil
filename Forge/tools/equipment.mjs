// Bake Vael's browser relic and crest in the same local axes as the glove.
import fs from 'node:fs'
import path from 'node:path'
import * as T from 'three'
const read=name=>fs.readFileSync(new URL('../../Web/'+name,import.meta.url),'utf8')
const scene=read('scene.js')
const helpers=scene.slice(scene.indexOf(' let lod='),scene.indexOf(' function texture('))
const {blade,shield}=new Function('T',[
 helpers,read('vael.js'),read('rig.js'),
 `const root=new T.Group(),sunPlate=material(0x193878)
 const blade=relic(root,0),shield=crest(root)
 // Give the crest a relief sun in place of the browser's painted tile.
 const panel=shield.children.find(o=>o.material===sunPlate)
 panel.geometry.attributes.position.setZ(0,.121)
 for(let i=0;i<16;i++){
  const a=tau*i/16,d=i%2?.19:.226
  const ray=mesh(shield,new T.OctahedronGeometry(1),i%2?sun:metal,d*sin(a),.065+d*cos(a),.112)
  ray.rotation.z=-a;ray.scale.set(.035,d-.092,.021)
 }
 ring(shield,0,.065,.136,.119,metal,.016)
 oval(shield,0,.065,.141,.096,.096,.029,sun)
 return {blade,shield}`
].join('\n'))(T)
function save(name,obj){
 const vertices=[],colors=[],faces=[]
 obj.updateMatrixWorld(true)
 obj.traverse(m=>{
  if(!m.isMesh)return
  const {index,attributes:{position}}=m.geometry,base=vertices.length
  for(let i=0;i<position.count;i++){
   const p=new T.Vector3().fromBufferAttribute(position,i).applyMatrix4(m.matrixWorld)
   vertices.push([-p.z,-p.x,p.y])
   colors.push([...m.material.color.toArray(),1])
  }
  for(let i=0;i<(index?.count??position.count);i+=3)
   faces.push([0,1,2].map(k=>base+(index?index.getX(i+k):i+k)))
 })
 if(!faces.length||faces.length>10000||!vertices.flat().every(Number.isFinite)||
    !colors.flat().every(n=>n>=0&&n<=1))throw Error('Invalid equipment mesh')
 fs.writeFileSync(path.join(process.argv[2],name+'.json'),JSON.stringify({name,vertices,colors,faces}),{flag:'wx'})
 console.log(name,vertices.length,faces.length)
}
save('SunEdge',blade)
save('SunCrest',shield)
