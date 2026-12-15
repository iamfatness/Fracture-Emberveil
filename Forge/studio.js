import * as T from 'three'
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import {inspect} from './policy.mjs'
const $=s=>document.querySelector(s),canvas=$('canvas'),scene=new T.Scene(),renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true})
const camera=new T.PerspectiveCamera(34,1,.01,50),orbit=new OrbitControls(camera,canvas)
renderer.setPixelRatio(Math.min(devicePixelRatio,2))
new ResizeObserver(()=>{const w=canvas.clientWidth,h=canvas.clientHeight;renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix()}).observe(canvas)
function front(){camera.position.set(.12,1.12,3.95);orbit.target.set(0,1,0);orbit.update()}
front();orbit.minDistance=.4;orbit.maxDistance=10
const fill=new T.HemisphereLight(0xfffaff,0x909aca,1.5),key=new T.DirectionalLight(0xffebc5,2.4),rim=new T.DirectionalLight(0xafdeff,3)
key.position.set(4,6,5);rim.position.set(-4,2,-2);scene.add(key,fill,rim)
const stage=new T.Mesh(new T.CylinderGeometry(.81,.86,.055,80),new T.MeshStandardMaterial({color:0x141c27}))
stage.position.y=-.04;scene.add(stage)
const line=new T.Mesh(new T.TorusGeometry(.795,.004,6,100),new T.MeshBasicMaterial({color:0xd3aa65}))
line.rotation.x=Math.PI/2;line.position.y=-.01;scene.add(line)
let root,mixer,action,helper,playing=true,serial=0
function clip(a){
 mixer.stopAllAction();action=mixer.clipAction(a).reset().play();mixer.update(0)
 for(let b of $('#clips').children)b.classList.toggle('on',b.textContent===a.name)
}
function wire(){root.traverse(o=>{if(o.isMesh)o.material.wireframe=$('#wire').classList.contains('on')})}
async function openAsset(bytes,name){
 let token=++serial
 try{
 const s=inspect(bytes)
 let manager=new T.LoadingManager()
 manager.setURLModifier(u=>{if(!u.startsWith('blob:'))throw Error('External resource blocked');return u})
 let glb=await new GLTFLoader(manager).parseAsync(bytes.buffer,'')
 if(token!==serial)return
 if(root){scene.remove(root,helper);helper.dispose();mixer.stopAllAction();root.traverse(o=>{if(o.isMesh){o.geometry.dispose();o.material.map?.dispose();o.material.dispose();o.skeleton?.dispose()}})}
 root=glb.scene;scene.add(root);helper=new T.SkeletonHelper(root);scene.add(helper);helper.visible=$('#bones').classList.contains('on')
 mixer=new T.AnimationMixer(root);wire();front()
 $('#clips').replaceChildren()
 for(const a of glb.animations){let b=document.createElement('button');b.textContent=a.name;b.onclick=()=>clip(a);$('#clips').append(b)}
 clip(glb.animations.find(a=>a.name==='Idle'))
 $('#stats').textContent=s.triangles.toLocaleString('en-US')+' triangles   /   '+s.bones+' bones   /   '+s.clips.length+' clips'
 $('#name').textContent=name
 $('#status').textContent='Preview checks passed'
 }catch(e){$('#status').textContent='Rejected • '+e.message;console.error(e)}
}
$('#file').onchange=async e=>{let f=e.target.files[0];if(!f)return;if(f.size>16777216){$('#status').textContent='Over 16 MiB';return}await openAsset(new Uint8Array(await f.arrayBuffer()),f.name)}
$('#reset').onclick=front
$("#face").onclick=()=>{camera.position.set(.055,1.646,1.005);orbit.target.set(0,1.635,.055);orbit.update()}
$('#turn').onclick=e=>orbit.autoRotate=e.target.classList.toggle('on')
$('#bones').onclick=e=>{if(helper)helper.visible=e.target.classList.toggle('on')}
$('#wire').onclick=e=>{if(root){e.target.classList.toggle('on');wire()}}
$('#light').onchange=e=>{let i=e.target.selectedIndex;key.color.setHex([0xffebc5,0xffce98,0xff9d57][i]);rim.color.setHex([0xafdeff,0x6abfff,0xff4212][i]);fill.intensity=i?1:1.5}
$('img').onclick=e=>e.target.classList.toggle('full')
$('#pause').onclick=()=>{playing=!playing;$('#pause').textContent=playing?'Pause':'Play'}
$('#timeline').oninput=e=>{if(!action)return;if(playing)$('#pause').click();action.time=action.getClip().duration*e.target.value/1000;mixer.update(0)}
const clock=new T.Clock()
renderer.setAnimationLoop(()=>{
 const dt=Math.min(clock.getDelta(),.1)
 if(action&&playing){mixer.update(dt*Number($('#speed').value));$('#timeline').value=1000*action.time/action.getClip().duration}
 orbit.update();renderer.render(scene,camera)
})
openAsset(Uint8Array.from(atob('GLB_HERE'),c=>c.charCodeAt(0)),'Dawn Keeper · CMU motion')
