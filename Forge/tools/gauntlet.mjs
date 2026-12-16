// Bake a neutral mesh and optional joint transforms from the authored browser hand.
import fs from 'node:fs'
import * as T from 'three'
const s=fs.readFileSync(new URL('../../Web/scene.js',import.meta.url),'utf8')
function part(a,b){
 const i=s.indexOf(a),j=s.indexOf(b,i)
 if(i<0||j<=i)throw Error('Missing gauntlet boundary '+a)
 return s.slice(i,j)
}
// Use the same joint angles as the browser for the equipped hand.
const device=fs.readFileSync(new URL('../../Web/focus.js',import.meta.url),'utf8')
const closed=device.match(/^  digits\.forEach\(\(\[base,middle,tip\],i\)=>\{[\s\S]*?^  \}\)/m)?.[0]
if(!closed)throw Error('Missing equipped pose')
const {wrist:grip,digits,articulate,hold}=new Function('T',[
 part(' let lod=', ' function texture('),
 'const hands=new T.Scene()',
 part(' const wrist=group(hands)',' const sleeves='),
 part(' const shell=group(wrist)',' let focus=group(hands)'),
 process.argv.includes('--rig') ? `
 const sleeve=group(wrist)
 cyl(sleeve,0,-.409,0,.102,.138,.382,ink,24)
 cyl(sleeve,0,-.248,0,.115,.115,.018,bronze,24)
 cyl(sleeve,0,-.255,0,.116,.116,.006,gilt,24)
 for(let j=0;j<4;j++){
  const r=.11+.005*j
  cyl(sleeve,0,-.284-.051*j,0,r,r+.003,.042,enamelBlue,24)
 }
 forgeSection(sleeve)` : '',
 'function hold(){'+closed+'}',
 'wrist.rotation.set(-.71,.28,-.48);fingers.forEach(j=>j.rotation.x=-.63);articulate(0);wrist.position.set(0,0,0);return {wrist,digits,articulate,hold}'
].join('\n'))(T)
grip.updateMatrixWorld()
const vertices=[],faces=[],colors=[],weights=[],normals=[]
const bones=[grip,...digits.flat()]
const names=['Palm',...digits.flatMap((chain,d)=>chain.map((_,i)=>'Finger_'+d+'_'+i))]
const convert=new T.Matrix4().set(0,0,-1,0, -1,0,0,0, 0,1,0,0, 0,0,0,1)
function pose(){
 return bones.map(b=>convert.clone().multiply(b.matrixWorld).toArray())
}
grip.traverse(m=>{
 if(!m.isMesh)return
 let parent=m.parent
 while(parent&&!bones.includes(parent))parent=parent.parent
 const index=bones.indexOf(parent)
 if(index<0)throw Error('Missing grip bone')
 const g=m.geometry,{position,color,normal}=g.attributes,offset=vertices.length
 const transform=new T.Matrix3().getNormalMatrix(m.matrixWorld)
 for(let i=0;i<position.count;i++){
  const p=new T.Vector3().fromBufferAttribute(position,i).applyMatrix4(m.matrixWorld)
  vertices.push([-p.z,-p.x,p.y])
  const n=new T.Vector3().fromBufferAttribute(normal,i).applyNormalMatrix(transform)
  normals.push([-n.z,-n.x,n.y])
  weights.push(index)
  colors.push([color.getX(i),color.getY(i),color.getZ(i),1])
 }
 for(let i=0;i<g.index.count;i+=3)faces.push([0,1,2].map(j=>offset+g.index.getX(i+j)))
})
if(!faces.length||faces.length>50000||!vertices.flat().every(Number.isFinite))throw Error('Bad grip mesh')
const data={vertices,faces,colors}
if(process.argv.includes('--rig')){
 const bind=pose(),frames=[]
 const angles=grip.rotation.clone()
 for(let frame=0;frame<=30;frame++){
  const release=Math.max(0,(frame-15)/15)
  const curl=frame<=15?1.35-.72*frame/15:.63-.53*release
  digits.forEach(chain=>chain[1].rotation.x=-curl)
  articulate(release)
  if(process.argv.includes('--hold')){
   hold()
   // Tighten the middle joints slightly under load.
   digits.slice(1).forEach(chain=>chain[1].rotation.x-=.08*frame/30)
  }
  grip.rotation.copy(angles)
  grip.position.set(0,0,0)
  grip.updateMatrixWorld(true)
  frames.push(pose())
 }
 Object.assign(data,{normals,weights,names,parents:bones.map(b=>bones.indexOf(b.parent)),bind,frames})
}
fs.writeFileSync(process.argv[2],JSON.stringify(data),{flag:'wx'})
console.log('Grip triangles',faces.length)
