// Evaluate the same gauntlet geometry as the browser and freeze the resting grip for UE.
import fs from 'node:fs'
import * as T from 'three'
const s=fs.readFileSync(new URL('../../Web/scene.js',import.meta.url),'utf8')
function part(a,b){
 const i=s.indexOf(a),j=s.indexOf(b,i)
 if(i<0||j<=i)throw Error('Missing gauntlet boundary '+a)
 return s.slice(i,j)
}
const grip=new Function('T',[
 part(' let lod=', ' function texture('),
 'const hands=new T.Scene()',
 part(' const wrist=group(hands)',' const sleeves='),
 part(' const shell=group(wrist)',' let focus=group(hands)'),
 'wrist.rotation.set(-.71,.28,-.48);fingers.forEach(j=>j.rotation.x=-.63);articulate(0);wrist.position.set(0,0,0);return wrist'
].join('\n'))(T)
grip.updateMatrixWorld()
const vertices=[],faces=[],colors=[]
grip.traverse(m=>{
 if(!m.isMesh)return
 const g=m.geometry,{position,color}=g.attributes,offset=vertices.length
 for(let i=0;i<position.count;i++){
  const p=new T.Vector3().fromBufferAttribute(position,i).applyMatrix4(m.matrixWorld)
  vertices.push([-p.z,-p.x,p.y])
  colors.push([color.getX(i),color.getY(i),color.getZ(i),1])
 }
 for(let i=0;i<g.index.count;i+=3)faces.push([0,1,2].map(j=>offset+g.index.getX(i+j)))
})
if(!faces.length||faces.length>50000||!vertices.flat().every(Number.isFinite))throw Error('Bad grip mesh')
fs.writeFileSync(process.argv[2],JSON.stringify({vertices,faces,colors}),{flag:'wx'})
console.log('Grip triangles',faces.length)
