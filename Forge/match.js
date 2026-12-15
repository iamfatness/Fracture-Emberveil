import * as THREE from 'three'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import {clone} from 'three/examples/jsm/utils/SkeletonUtils.js'
import {inspect} from './policy.mjs'
export const engine=THREE
export async function load(){
 const bytes=Uint8Array.from(atob('EMBED_VAEL'),c=>c.charCodeAt(0))
 inspect(bytes)
 const {scene,animations}=await new GLTFLoader().parseAsync(bytes.buffer,'')
 return function instance(root){
  const body=clone(scene),mixer=new THREE.AnimationMixer(body)
  body.traverse(m=>{if(m.isSkinnedMesh){m.castShadow=true;m.receiveShadow=true;m.frustumCulled=false}})
  root.add(body)
  const actions=new Map(animations.map(c=>[c.name,mixer.clipAction(c)]))
  let current,previousShot=0,remaining=0
  return function animate(q,move,fall,dt){
   if(previousShot!==q.shot&&q.flash)remaining=.55
   previousShot=q.shot
   const name=remaining>0?'Sweep':q.active?'Guard':q.lift>.01?'Jump':move>.55?'Run':move>.1?'Walk':'Idle'
   remaining=Math.max(0,remaining-dt)
   const next=actions.get(name)
   if(next!==current){
    current?.fadeOut(.105)
    current=next.reset().fadeIn(.105).play()
   }
   body.position.y=q.lift-.58*fall
   body.rotation.x=-fall*1.42
   mixer.update(dt)
   return name
  }
 }
}
