// Dimensions in court units. Horizontal simulation maps to world X,Z.
/*CARRY*/
const renderStats={}
// Internal raster width, shadow size, decorative motes per skill, LOD thresholds in court units.
const presets={low:[960,0,2,3,7],competitive:[1280,0,3,4,9],medium:[1280,512,5,5,10],high:[1920,1024,9,7,13],epic:[2560,2048,14,9,16]}
function buildCourt(T){
 const renderer=new T.WebGLRenderer({antialias:true}),scene=new T.Scene(),cam=new T.PerspectiveCamera(73,16/9,.025,140)
 // Keep WebGL and HUD in separate compositor layers during play. Capture utilities
 // drawing behind the menu still receive a complete frame on the HUD canvas.
 const layered=!url.searchParams.has('copyFrame')
 if(layered){
  renderer.domElement.id='worldLayer'
  renderer.domElement.setAttribute('aria-hidden','true')
  c.before(renderer.domElement)
 }
 renderer.info.autoReset=false
 // Read completed GPU queries later. Waiting on an active query stalls rendering.
 const gl=renderer.getContext(),timer=gl.getExtension('EXT_disjoint_timer_query_webgl2')
 const pending=[]
 function beginTiming(){
  if(!timer)return null
  if(gl.getParameter(timer.GPU_DISJOINT_EXT)){
   pending.splice(0).forEach(q=>gl.deleteQuery(q))
   delete renderStats.gpuMs
  }
  while(pending.length&&gl.getQueryParameter(pending[0],gl.QUERY_RESULT_AVAILABLE)){
   const q=pending.shift()
   renderStats.gpuMs=gl.getQueryParameter(q,gl.QUERY_RESULT)/1e6
   gl.deleteQuery(q)
  }
  if(pending.length>=8)return null
  const q=gl.createQuery()
  if(q)gl.beginQuery(timer.TIME_ELAPSED_EXT,q)
  return q
 }
 let preset
 function configure(){
  preset=presets[quality.value]
  renderer.setSize(preset[0],preset[0]*9/16,false)
  renderer.shadowMap.enabled=!!preset[1]
  if(key.shadow.map){key.shadow.map.dispose();key.shadow.map=null}
  key.shadow.mapSize.set(preset[1]||512,preset[1]||512)
 }
 scene.add(cam)
 scene.fog=new T.FogExp2(0x655576,.018)
 renderer.shadowMap.enabled=true
 renderer.shadowMap.type=T.PCFSoftShadowMap
 let lod=0
 const pi=Math.PI,tau=2*pi,{sin,cos}=Math,coal=0x171d30,slate=0x384257,metal=0xe0a752,ivory=0xe9e0c8,fire=0xff762d,mint=0x45f9ff,sun=0xffdb78
 const palettes=[sun,fire,mint],geos=new Map(),mats=new Map()
 function group(p,x=0,y=0,z=0){let b=new T.Group();p.add(b);b.position.set(x,y,z);return b}
 function geo(k,make){if(!geos.has(k))geos.set(k,make());return geos.get(k)}
 function material(color,glow=false){
 if(typeof color==='object')return color
 let k=color+':'+glow
 if(!mats.has(k))mats.set(k,glow?new T.MeshBasicMaterial({color}):new T.MeshStandardMaterial({color,metalness:color===metal?.56:.16,roughness:color===metal?.28:.66}))
 return mats.get(k)}
 function mesh(p,geometry,col,x,y,z,glow=false){let m=new T.Mesh(geometry,material(col,glow));p.add(m);m.position.set(x,y,z);return m}
 function box(p,x,y,z,a,b,d,col,lit=false){let m=mesh(p,geo('box',()=>new T.BoxGeometry()),col,x,y,z,lit);m.scale.set(a,b,d);return m}
 function oval(p,x,y,z,a,b,d,col,lit=false){let m=mesh(p,geo('oval'+lod,()=>new T.SphereGeometry(1,[12,8,5][lod],[9,5,3][lod])),col,x,y,z,lit);m.scale.set(a,b,d);return m}
 function cyl(p,x,y,z,a,b,h,col,n=10,lit=false){
 if(lod)n=Math.min(n,lod===1?7:5)
 let m=mesh(p,geo([a,b,n].join(),()=>new T.CylinderGeometry(a,b,1,n)),col,x,y,z,lit);m.scale.y=h;return m}
 function ring(p,x,y,z,r,col,th=.018){return mesh(p,geo('r'+r+':'+th+':'+lod,()=>new T.TorusGeometry(r,th,[5,4,3][lod],[40,18,10][lod])),col,x,y,z,true)}
 function texture(size,fn){let c=document.createElement('canvas');c.width=c.height=size;fn(c.getContext('2d'),size);let tex=new T.CanvasTexture(c);tex.colorSpace=T.SRGBColorSpace;return tex}
 const fade=texture(128,(ctx,s)=>{let f=ctx.createRadialGradient(64,64,0,64,64,64);f.addColorStop(0,'white');f.addColorStop(.22,'#ffffff80');f.addColorStop(1,'#ffffff00');ctx.fillStyle=f;ctx.fillRect(0,0,s,s)})
 function glow(p,x,y,z,r,color){
 let k='glow'+color;if(!mats.has(k))mats.set(k,new T.SpriteMaterial({map:fade,color,transparent:true,blending:T.AdditiveBlending,depthWrite:false}))
 let m=new T.Sprite(mats.get(k));m.position.set(x,y,z);m.scale.setScalar(r);p.add(m);return m}
 const shadowMat=new T.MeshBasicMaterial({map:fade,color:0x000000,transparent:true,depthWrite:false,opacity:.95})
 function shade(p,x,z,w,d){let m=mesh(p,geo('plane',()=>new T.PlaneGeometry()),shadowMat,x,.018,z);m.scale.set(w,d,1);m.rotation.x=-pi/2}
 // Batch unmoving architecture and armor in their local coordinate systems.
 function batch(p){
 p.updateWorldMatrix(true,true)
 let inv=p.matrixWorld.clone().invert(),sets=new Map()
 for(let m of [...p.children])if(m.isMesh&&!m.material.transparent){
 let key=m.geometry.uuid+m.material.uuid
 if(!sets.has(key))sets.set(key,[]);sets.get(key).push(m)}
 for(let list of sets.values())if(list.length>1){
 let a=new T.InstancedMesh(list[0].geometry,list[0].material,list.length);a.castShadow=true;a.receiveShadow=true
 list.forEach((m,i)=>{a.setMatrixAt(i,new T.Matrix4().multiplyMatrices(inv,m.matrixWorld));p.remove(m)});p.add(a)}
 }
 const hemi=new T.HemisphereLight(0xffede4,0x8c86bc,1.65),key=new T.DirectionalLight(0xffd3a0,2.55),rim=new T.DirectionalLight(0x8fdaff,2.1)
 key.castShadow=true;key.shadow.mapSize.set(1024,1024)
 Object.assign(key.shadow.camera,{left:-14,right:14,top:14,bottom:-14,near:.3,far:48});key.shadow.camera.updateProjectionMatrix()
 key.shadow.normalBias=.018;key.shadow.bias=-.0004
 key.position.set(13,22,11);rim.position.set(-6,3,-5);scene.add(hemi,key,rim)
 const skyline=new T.TextureLoader().load('SKYLINE')
 skyline.colorSpace=T.SRGBColorSpace;skyline.wrapS=T.MirroredRepeatWrapping
 // Preserve the eclipse projection below the clouds. Extend the upper sky
 // into a fading dome so a wide view or upward aim never exposes the clear color.
 scene.background=new T.Color(0x0b1126)
 const skyBands=[[0,86,1,0],[63,34,1,0],[67,29,.99,.12],[68,26,.94,.72],[68,22,.5+22/59,1],[68,-29.5,0,1]]
 const dome=new T.CylinderGeometry(68,68,59,96,skyBands.length-1,true)
 const tint=[],{position,uv}=dome.attributes
 for(let i=0;i<position.count;i++){
  const [radius,height,v,alpha]=skyBands[Math.floor(i/97)]
  position.setXYZ(i,position.getX(i)*radius/68,height,position.getZ(i)*radius/68)
  // Use two mirrored spans around the cylinder. Keep the old 3x angular
  // scale at each gate, then ease to the edges of the mountain panorama.
  const u=uv.getX(i)
  uv.setXY(i,2*u+sin(4*pi*(u-.25))/(4*pi),v)
  tint.push(1,1,1,alpha)
 }
 dome.setAttribute('color',new T.Float32BufferAttribute(tint,4))
 const skyMat=new T.MeshBasicMaterial({map:skyline,side:T.BackSide,fog:false,vertexColors:true,transparent:true,depthWrite:false})
 const horizon=mesh(scene,dome,skyMat,0,13,0)
 horizon.renderOrder=-100
 const stars=[]
 for(let i=0;i<520;i++){
  const h=.51+.49*(i+.5)/520,r=Math.sqrt(1-h*h),a=i*2.39996+sin(i*74)*.19
  stars.push(62*r*cos(a),62*h,62*r*sin(a))
 }
 const night=new T.BufferGeometry()
 night.setAttribute('position',new T.Float32BufferAttribute(stars,3))
 const specks=new T.Points(night,new T.PointsMaterial({size:1.25,sizeAttenuation:false,color:0xc9dfff,opacity:.56,transparent:true,depthWrite:false}))
 specks.renderOrder=-99
 horizon.add(specks)
 /*COURT*/
 const levels=[],shades=[]
 function level(forge,n){
 let root=group(scene),b=group(root),accent=forge?fire:sun
 const marks=landmarks(forge,n)
 for(const [x,z,w,d,h] of terraces(forge,n)){
  const mark=marks[z<0?0:1]
  box(b,x,h/2,z,w,h,d,ashlar)
 box(b,x,h-.089,z,w+.014,.036,d+.024,metal)
 box(b,x,h-.032,z,w+.012,.083,d+.016,ashlar)
  if(forge)box(b,x-Math.sign(x)*w*.46,h+.01,z,.065,.025,d,mark.color,true)
  else box(b,x,h+.01,z-Math.sign(z)*d*.46,w,.025,.065,mark.color,true)
  // A second luminous inlay distinguishes the crest from its walkable steps.
  if(h>=(n===5&&!forge?1.4:1))box(b,x,h+.012,z,w*.74,.018,d*.07,mark.color,true)
 }
 // Painted plaques sit flush with the two climbable faces. No extra collision.
 for(const mark of marks){
  const sign=Math.sign(mark.y),height=floorAt(forge,mark.x,mark.y,n)
  const ink=texture(256,ctx=>{
   const light='#'+mark.color.toString(16)
   ctx.fillStyle='#101c2c';ctx.fillRect(0,0,256,256)
   ctx.strokeStyle=light;ctx.lineWidth=5;ctx.strokeRect(6,7,244,242)
   ctx.fillStyle=light;ctx.translate(128,93)
   ctx.beginPath();ctx.arc(0,0,42,0,tau);ctx.fill()
   if(sign<0){
    ctx.fillStyle='#101c2c';ctx.beginPath();ctx.arc(18,-12,37,0,tau);ctx.fill()
   }else for(let i=0;i<8;i++){ctx.rotate(pi/4);ctx.fillRect(-3,48,6,19)}
   ctx.font='bold 45px Georgia';ctx.textAlign='center';ctx.fillStyle='#ffe7bd'
   ctx.fillText(mark.name.toUpperCase(),0,118,225)
  })
  const plaque=mesh(b,new T.PlaneGeometry(forge?.48:.72,height*.74),new T.MeshBasicMaterial({map:ink}),
   forge?mark.x+sign*.812:0,height*.53,forge?mark.y:mark.y-sign*.962)
  plaque.rotation.y=forge?sign*pi/2:sign<0?0:pi
 }
 // Inlaid brass leads around the staging piers. Opposite lanes have different heraldry.
 const slice=!forge&&n===5
 shades[forge?1:slice?2:0]=courtyardShade(root,n,forge)
 if(slice)for(const side of [-1,1])for(const flank of [-1,1]){
  const enamel=flank<0?0x32728c:0x884635
  for(const [x,z,len,turn] of [[20.4,5.65,4.7,0],[17,8,7,1],[13.36,5.85,4.3,0],[9.5,8,7.72,1],[5.65,7.37,1.26,0]]){
   box(b,side*x,.022,flank*z,turn?len:.06,.016,turn?.06:len,metal)
  }
  for(let i=0;i<3;i++)for(const sign of [-1,1])
   box(b,side*13.36+sign*.16,.027,flank*(4.55+i*.53),.09,.02,.45,enamel,true).rotation.y=-flank*sign*.89
 }
 const stone=forge?0x322836:slate
 const parapet=ashlar.clone()
 parapet.map=masonry.clone()
 parapet.map.repeat.x=10;parapet.map.needsUpdate=true
 parapet.bumpMap=parapet.map
 for(let [a,z,c,f] of courtBlocks(forge,n)){
 let x=(a+c)/2,y=(z+f)/2,w=c-a,d=f-z,edge=w>5||d>5,h=edge?1.35:forge?2.8:3.25
 box(b,x,h/2,y,w,h,d,slice?(edge?parapet:ashlar):stone)
 if(slice&&!edge)pierDetail(b,x,y,w,d,h)
 else if(!edge)shade(b,x,y,w*2.35,d*2.35)
 for(let j of [.1,.26,h-.18,h])box(b,x,j,y,w+.07,.085,d+.07,j===h?metal:coal)
 for(let sign of [-1,1]){
 for(let side of [-1,1]){
 let X=x+sign*(w/2-.08),Z=y+side*(d/2-.08)
 cyl(b,X,h*.5,Z,.135,.18,h,coal,8)
 for(let j of [.35,h-.32])cyl(b,X,j,Z,.19,.19,.09,metal,8)
 if(!edge)cyl(b,X,h+.35,Z,.01,.18,.72,metal,6)
 }
 if(edge||slice)continue
 for(let axis of [0,1]){
 let X=x+(axis?0:sign*(w/2+.015)),Z=y+(axis?sign*(d/2+.015):0)
 box(b,X,h*.58,Z,axis?.79:.04,h*.8,axis?.04:.79,forge?0x1a111b:0x193553)
 for(let j of [-1,1]){
 let inset=axis?.56:.57
 let offset=j*inset
 box(b,X+(axis?offset:sign*.03),h*.5,Z+(axis?sign*.03:offset),axis?.04:.05,h*.83,axis?.05:.04,metal)
 }
 for(let i=-2;i<=2;i++){
 let height=(forge?1.42:.95)-Math.abs(i)*.19
 box(b,X+(axis?i*.136:sign*.045),h*.61,Z+(axis?sign*.045:i*.136),axis?.045:.05,height,axis?.05:.045,accent,true)}
 glow(root,X+(axis?0:sign*.1),h*.62,Z+(axis?sign*.1:0),1.6,accent)
 }}
 if(forge&&!edge){
 cyl(b,x,h+.44,y,.65,.73,.86,coal)
 for(let j of [.16,.44,.72])cyl(b,x,h+j,y,.73,.73,.078,fire,16,true)
 cyl(b,x,h+1.23,y,.2,.68,.79,stone)
 }else if(!edge){cyl(b,x,h+.2,y,.44,.22,.4,metal);oval(b,x,h+.55,y,.15,.48,.15,sun,true);glow(root,x,h+.57,y,2,fire)}
 }
 for(let s of [-1,1])for(let axis of [0,1]){
 if(slice){gallery(b,s,axis);continue}
 let wall=group(root,axis?0:s*18.5,0,axis?s*13.5:0);if(!axis)wall.rotation.y=pi/2
 let count=axis?6:4
 for(let j=-count;j<=count;j++){
 let x=j*3,h=axis?5.3:3.5
 if(!j&&!axis)continue
 cyl(wall,x,h*.5,0,.26,.39,h,coal)
 for(let y of [1.6,h-.5,h])cyl(wall,x,y,0,.4,.4,.115,metal)
 cyl(wall,x,h+1,0,.01,.4,2,stone)
 if(forge){box(wall,x,h*.54,0,.24,h*.84,.82,coal);box(wall,x,h*.56,0,.26,h*.72,.84,fire,true)}
 else if(j<count&&(axis||j!==-1)){
 for(let k of [-1,1])box(wall,x+1.5+k*.75,h-.49,0, .24,1.88,.33,stone).rotation.z=k*1.02
 }
 if(j%2){box(wall,x,h-.9,0,.85,2.36,.86,forge?0x551d1d:0x124564);box(wall,x,h-1.92,0,.86,.07,.87,metal)}
 }
 batch(wall)}
 batch(b);return root}
 // Single legible capture edge and a quiet, tinted scoring surface.
 const objective=group(scene)
 const border=mesh(objective,new T.RingGeometry(.973,1,96),sun,0,.026,0,true)
 border.material=border.material.clone();border.rotation.x=-pi/2
 const disc=mesh(objective,new T.CircleGeometry(.973,96),new T.MeshBasicMaterial({transparent:true,opacity:.095,depthWrite:false}),0,.019,0)
 disc.rotation.x=-pi/2
 const markers=group(objective)
 for(let i=0;i<16;i++){
  const a=i*tau/16
  box(markers,.93*cos(a),.036,.93*sin(a),i%4?.032:.066,.014,.013,ivory,true).rotation.y=-a
 }
 batch(markers)
 const motes=new T.BufferGeometry(),dust=new Float32Array(360*3)
 for(let j=0;j<dust.length;j+=3){dust[j]=Math.random()*24-12;dust[j+1]=Math.random()*7;dust[j+2]=Math.random()*18-9}
 motes.setAttribute('position',new T.BufferAttribute(dust,3))
 scene.add(new T.Points(motes,new T.PointsMaterial({color:0xffbf65,size:.063,map:fade,transparent:true,blending:T.AdditiveBlending,depthWrite:false})))
 const atlas=new T.TextureLoader().load('HEROATLAS',refreshPortrait)
 atlas.colorSpace=T.SRGBColorSpace
 const enamel=new T.MeshStandardMaterial({map:atlas,roughness:.49,metalness:.14})
 // Remap front/side UV coordinates into each hero's atlas column.
 function dress(m,h,row){
 let base=m.geometry
 m.geometry=geo('dress'+base.uuid+h+row,()=>{
 let geo=base.clone(),pos=geo.attributes.position,uv=geo.attributes.uv
 geo.computeBoundingBox()
 let size=geo.boundingBox.getSize(new T.Vector3())
 for(let i=0;i<pos.count;i++){
 let x=pos.getX(i)/size.x,y=(pos.getY(i)-geo.boundingBox.min.y)/size.y-.5,z=pos.getZ(i)/size.z
 let u=Math.min(.976,Math.max(.024,.5+x*.98))
 let v=Math.min(.98,Math.max(.02,.5+y))
 if(!row){
 v=Math.min(.98,Math.max(.02,.66+y*1.33))
 let ridge=Math.exp(-x*x*195-(y+.13)**2*46)*.064
 if(z>0)pos.setZ(i,(z+ridge)*size.z)
 }
 uv.setXY(i,(h+u)/3,[.685,.367,.006][row]+v*[.31,.31,.356][row])
 }
 return geo})
 m.material=enamel
 return m
 }
 const sunMap=new T.TextureLoader().load('SUNIMAGE',refreshPortrait)
 sunMap.colorSpace=T.SRGBColorSpace;sunMap.anisotropy=4
 const sunPlate=new T.MeshStandardMaterial({map:sunMap,roughness:.48,metalness:.19,side:T.DoubleSide})
 const championMats={}
 const silk=new Map()
 function brocade(color){
  if(!silk.has(color)){
   const map=texture(256,(ctx,s)=>{
    ctx.fillStyle='#'+color.toString(16).padStart(6,'0')
    ctx.fillRect(0,0,s,s)
    const wash=ctx.createLinearGradient(0,0,0,s)
    wash.addColorStop(0,'#050926aa');wash.addColorStop(.52,'#16102611');wash.addColorStop(1,'#08092b99')
    ctx.fillStyle=wash;ctx.fillRect(0,0,s,s)
    ctx.strokeStyle='#d3ae69'
    for(const k of [5,14]){
     ctx.lineWidth=k===5?6:2;ctx.strokeRect(k,k,s-2*k,s-2*k)
    }
    for(let i=0;i<3;i++){
     ctx.lineWidth=i===1?5:2
     ctx.beginPath();ctx.moveTo(15,184+i*7);ctx.lineTo(128,213+i*7);ctx.lineTo(241,184+i*7);ctx.stroke()
    }
    ctx.translate(128,112);ctx.scale(1,.38)
    for(let i=0;i<8;i++){
     ctx.rotate(pi/4);ctx.beginPath();ctx.moveTo(0,13);ctx.lineTo(9,32)
     ctx.lineTo(0,i%2?53:86);ctx.lineTo(-9,32);ctx.closePath();ctx.lineWidth=3;ctx.stroke()
    }
   })
   const mat=new T.MeshStandardMaterial({map,roughness:.78,side:T.DoubleSide})
   mat.userData.champion=color
   championMats[color]=mat;silk.set(color,mat)
  }
  return silk.get(color)
 }
 const harnessMap=new T.TextureLoader().load('REGALIAIMAGE',refreshPortrait)
 harnessMap.colorSpace=T.SRGBColorSpace
 harnessMap.anisotropy=4
 const harness=new T.MeshStandardMaterial({map:harnessMap,bumpMap:harnessMap,bumpScale:.0035,roughness:.43,metalness:.26,side:T.DoubleSide})
 harness.userData.champion=9
 championMats[9]=harness
 function championSurface(m,code,row){
  if(row){
   const g=m.geometry,v=g.attributes.position,uv=g.attributes.uv
   g.computeBoundingBox()
   const bounds=g.boundingBox,size=bounds.getSize(new T.Vector3())
   const tile=code-3
   // Keep the crest on the breast. Use smaller areas of filigree for segmented trim.
   for(let i=0;i<v.count;i++){
    const x=(v.getX(i)-bounds.min.x)/size.x,y=(v.getY(i)-bounds.min.y)/size.y
    let u=.035+.93*x,t=.045+.91*y
    if(row===2){u=.125+.75*x;t=.035+.39*y}
    if(row===3){u=.04+.35*x;t=.17+.49*y}
    if(row===4){u=.025+.95*x;t=.012+.18*y}
    uv.setXY(i,(tile%3+u)/3,(1-Math.floor(tile/3)+t)/2)
   }
   m.material=harness;return m
  }
  if(!championMats[code]){
   const map=new T.TextureLoader().load(document.querySelectorAll('.hero img')[code].src)
   map.colorSpace=T.SRGBColorSpace
   const mat=new T.MeshStandardMaterial({map,roughness:.77})
   mat.userData.champion=code
   championMats[code]=mat
  }
  const p=m.geometry.attributes.position,uv=m.geometry.attributes.uv
  for(let i=0;i<p.count;i++){
   uv.setXY(i,.5+p.getX(i)*2.03,.63+p.getY(i)*2.06)
  }
  m.material=championMats[code];return m
 }
 /*PERFORMANCE*/
 /*FACE*/
 /*VAEL*/
 /*RIG*/
 const meshesByHero=new Map()
 const frustum=new T.Frustum(),projection=new T.Matrix4(),bounds=new T.Sphere()
 function figure(code){
 const h=code<3?code:code%3===2?2:1
 let root=group(scene),fx=group(root)
 let {body,pelvis,torso,hips,arms,cape,tip,locks,head,light}=makeBody(h,root,code)
 // Only geometry is shared. Every actor keeps an independent skeleton.
 const skins=b=>b.children.filter(o=>o.isSkinnedMesh)
 const parts=skins(body)
 if(!meshesByHero.has(code)){
  const tiers=[parts.map(o=>o.geometry)]
  for(lod=1;lod<=2;lod++){
   const proxy=skins(makeBody(h,new T.Group(),code).body)
   tiers.push(proxy.map(o=>o.geometry))
  }
  lod=0
  meshesByHero.set(code,tiers)
 }
 const tiers=meshesByHero.get(code)
 const faceOffset=(units.length*.731)%4
 let detail=-1
 const footprint=contact(root,0,0,1.73,1.29)
 const castShade=contact(scene,0,0,1.09,2.42);castShade.rotation.order='YXZ';castShade.rotation.y=.87
 let cast=glow(arms[1].elbow,0,-.377,.02,.41,light)
 let spell=oval(arms[1].elbow,0,-.375,0,.064,.069,.058,light,true)
 let band=ring(fx,0,h===0?1:.08,0,code===2?4:code===6?3.5:code===3?3:h===0?.92:.67,light,.025)
 if(h!==0)band.rotation.x=pi/2
 let veilArc,bubble
 if(h===0){
  bubble=oval(fx,0,1,0,1,1.13,1,sun,true)
  bubble.material=new T.MeshBasicMaterial({color:sun,transparent:true,opacity:.18,depthWrite:false})
  veilArc=group(fx)
  // Local +Z is forward. Keep the same endpoints on the rim and wall.
  const sector=(height,y,opacity)=>{
   const geo=new T.CylinderGeometry(.94,.94,height,32,1,true,-veilHalfAngle,2*veilHalfAngle)
   mesh(veilArc,geo,new T.MeshBasicMaterial({color:sun,transparent:true,opacity,
    depthWrite:false,side:T.DoubleSide}),0,y,0)
  }
  sector(1.52,.87,.105);sector(.025,.11,.92);sector(.016,1.63,.65)
  for(const sign of [-1,1])cyl(veilArc,sign*.94*sin(veilHalfAngle),.87,.94*cos(veilHalfAngle),.014,.014,1.52,sun,5,true)
 }
 let wisps=[]
 for(let i=0;i<14;i++)wisps.push(glow(fx,0,0,0,.45,light))
 let lastLift=0,landing=0,sampleTime=0,pace=0,heading=1,lateral=0,cycle=0,velocity=0,block=0,phase=0,move=0,attack=0,oldX,oldZ,prevShot=0,prevHP=0,impact=0,fall=0,trail=[],yaw
 if(h===1)for(let i=0;i<10;i++)trail.push(glow(scene,0,0,0,.7,fire))
 return (q,p,t,dt,simTime)=>{
 castShade.visible=false
 const hidden=q===p||q.x===undefined
 if(hidden){
  root.visible=false;trail.forEach(m=>m.visible=false);oldX=undefined
  velocity=move=block=phase=attack=impact=landing=fall=prevShot=prevHP=lastLift=0
  return
 }
 const snap=oldX==null||Math.hypot(q.x-oldX,q.y-oldZ)>3.5
 let dx=snap?0:q.x-oldX,dz=snap?0:q.y-oldZ
 oldX=q.x;oldZ=q.y
 let travel=Math.hypot(dx,dz)
 if(trail.length)trail.forEach((m,i)=>{m.visible=!!q.active&&!q.dead&&i<3;if(m.visible)m.position.set(q.x-i*.29*cos(q.a),.55+.38*sin(i*12+t*15),q.y-i*.29*sin(q.a))})
 // A late join or a freshly allocated actor has no defeat to animate.
 fall=q.dead?(snap?1:Math.min(1,fall+dt*2.3)):0
 root.visible=fall<1
 if(!root.visible)return
 bounds.center.set(q.x,1+q.lift,q.y)
 bounds.radius=1.85
 const visible=frustum.intersectsSphere(bounds)
 // Preserve support area cues and dash trails even when the caster is offscreen.
 parts.forEach(o=>o.visible=visible)
 const distance=bounds.center.distanceTo(cam.position)
 if(q.team===p.team&&distance<1.41){root.visible=false;return}
 if(distance<.92){root.visible=false;return}
 const tier=distance>preset[4]+(detail===2?-.4:.4)?2:distance>preset[3]+(detail>=1?-.3:.3)?1:0
 if(detail!==tier){
  if(h===0&&tier!==0)neutralFace(head)
  parts.forEach((o,i)=>o.geometry=tiers[tier][i])
  detail=tier
 }
 let alpha=1-Math.exp(-dt*18)
 if(snap||yaw===undefined)yaw=q.a
 yaw+=Math.atan2(sin(q.a-yaw),cos(q.a-yaw))*alpha
 footprint.position.y=.031+floorAt(layoutForge,q.x,q.y)
 castShade.visible=visible&&!preset[1]&&footprint.position.y<.1
 castShade.position.set(q.x-.52,.032,q.y-.44)
 root.position.set(q.x,0,q.y);root.rotation.y=pi/2-yaw
 let air=Math.min(1,Math.abs(q.vy)*.32)
 const speed=Math.min(heroes[code][5]*1.35,travel/Math.max(dt,.001))
 move+=(Math.min(1,speed/3)*(1-air)-move)*alpha
 phase+=Math.min(.62,travel*pi/strides[code][1])
 let forward=(dx*cos(yaw)+dz*sin(yaw))/(travel+.00001),strafe=(dx*sin(yaw)-dz*cos(yaw))/(travel+.00001)
 if(!h){
  landing=!snap&&lastLift>0&&!q.lift?1:landing*Math.exp(-dt*14)
  lastLift=q.lift
 }
 if(q.shot!==prevShot&&q.flash)attack=1
 if(q.hp<prevHP)impact=1
 prevShot=q.shot;prevHP=q.hp;impact*=Math.exp(-dt*10)
 attack=Math.max(0,attack-dt*[1/.56,8.3,4.8][h])
 let push=sin(Math.pow(1-attack,.59)*pi)
 body.position.y=q.lift-.58*fall
 pelvis.position.y=.93+.032*move*Math.cos(phase*2)-.065*air
 pelvis.rotation.set(-fall*1.42,move*.113*sin(phase),fall*.16)
 const rush=q.active&&[1,3,4].includes(code)?Math.min(1,q.active*6):0
 torso.rotation.set(.073+.18*rush+.19*move-.18*impact-.24*q.pitch,(!h?-.89*push:.23*push)-.22*move*sin(phase),-.12*move*strafe)
 head.rotation.set(-.05-.14*move-.7*q.pitch+.084*impact,-torso.rotation.y*.72,0)
 cape.rotation.x=.22+rush*.37+move*.35+.065*sin(t*4);tip.rotation.x=.19*sin(t*5-phase*.21)+.5*move
 tip.rotation.z=.12*sin(t*3)+.12*move*strafe
 locks.rotation.x=.052*sin(t*5)+.095*move-.08*air;locks.rotation.z=.092*sin(t*4)*(move+.27)
 hips.forEach(({hip,knee,foot},j)=>{
 let k=j?1:-1,cycle=phase+pi*j,gait=sin(cycle)*move
 const readyPose=(1-move)*(1-air)*(1-fall)
 const weight=role(code)===0?.43:role(code)===2?.16:.31
 let bend=.112+weight*readyPose+move*(.2+.96*Math.pow(Math.max(0,cos(cycle)),2))+air*(j?.92:.55)
 hip.rotation.x=-gait*forward*.65-bend*.51-air*(j?.52:.12)
 hip.rotation.x+=k*.24*readyPose
 hip.rotation.z=k*(.075+.22*weight*readyPose)+gait*strafe*.51
 foot.rotation.y=k*.19*readyPose
 knee.rotation.x=bend
 foot.rotation.x=-bend*.45+move*.31*Math.max(0,cos(cycle))
 let {shoulder,elbow,hand}=arms[j]
 shoulder.rotation.z=k*(.145+.04*sin(t*2)+.26*air)
 shoulder.rotation.y=j?.12:-.08
 shoulder.rotation.x=(j?-.38-push*1.14-q.pitch*.65:h===0?-.33-.44*push:h===1?.04:-.22)+gait*.36*(j||h===1?1:.26)
 elbow.rotation.x=j?-1.04+push*.79:h===0?-1.14+.4*push:h===1?-.58:-.95
 hand.rotation.x=j?-.16+.3*push:0
 if(h!==0){
  const rest=readyPose*(1-push)
  shoulder.rotation.x+=rest*(j?.22:-.18)
  shoulder.rotation.z+=k*weight*.44*rest
  elbow.rotation.x-=rest*(j?.11:h===2?.08:.49)
  elbow.rotation.z+=k*(j?-.25:.13)*rest
  if(!j){
   pelvis.position.y-=readyPose*(weight*.112+.018)
   torso.rotation.y+=.27*rest
   head.rotation.y-=.26*rest
   torso.rotation.x+=weight*.21*rest+.019*sin(t*3+q.uid)
  }
 }
 })
 if(h===0&&!url.searchParams.has('legacyPose')){
  let blend=1-Math.exp(-dt*12)
  // Hold direction between server snapshots. The render rate may exceed simulation rate.
  if(snap||simTime<sampleTime)velocity=cycle=0
  pace=Math.min(3.4,speed)
  if(travel>.0001){heading=forward;lateral=strafe}
  sampleTime=simTime
  velocity+=(pace-velocity)*blend
  cycle=(cycle+dt*velocity/(1.36+.95*Math.min(1,Math.max(0,(velocity-1.2)/1.15))))%1
  block+=((q.active||q.blocking?1:0)-block)*blend
  performVael({pelvis,torso,head,hips,arms,cape,tip,locks},{clock:t,phase:cycle,speed:velocity,forward:heading,side:lateral*Math.min(1,velocity),air,jump:Math.max(0,Math.min(1,(5.35-(q.vy||0))/10.7)),guard:block,swing:1-attack,pitch:q.pitch,impact,fall,landing,faceOffset,facial:detail===0&&visible})
 }
 // A bright double pulse on the carried hand warns of a ready counter.
 const charge=code===0&&q.counterUntil>simTime?.5+.5*cos(12*t):0
 cast.scale.setScalar(.31+push*.9+charge*.53);spell.scale.setScalar(.045+push*.07+charge*.053)
 fx.visible=(q.active>0||!!q.blocking)&&distance>(h===0&&directional?1.15:2.25)&&!q.dead;band.visible=code===0&&!directional
 if(veilArc){
  bubble.visible=!directional;veilArc.visible=directional
  veilArc.rotation.y=yaw-q.a
 }
 fx.scale.setScalar(1)
 wisps.forEach((m,i)=>{m.visible=!(veilArc&&directional)&&i<preset[2];if(!m.visible)return;let a=t*2+i*tau/preset[2],r=code===2?3.84:code===6?3.4:.85;m.position.set(cos(a)*r,.19+((t+i*.43)%1)*1.4,sin(a)*r)})
 }
 }
 // First-person articulated gauntlet, rendered separately to avoid clipping the walls.
 const hands=new T.Scene(),eye=new T.PerspectiveCamera(70,16/9,.01,5)
 hands.add(hemi.clone(),key.clone(),rim.clone())
 const wrist=group(hands),fingers=[],bands=[],digits=[]
 // Cast metal and leather share one indexed draw per moving section of the hand.
 const armorFinish=new T.MeshStandardMaterial({vertexColors:true,metalness:.33,roughness:.39})
 const ink=0x101626,hide=0x282338,bronze=0x88492f,gilt=0xf6bc5f,enamelBlue=0x243758
 function forgeSection(node){
  let positions=[],normals=[],colors=[],indices=[]
  for(const m of [...node.children])if(m.isMesh){
   m.updateMatrix()
   const g=m.geometry,base=positions.length/3,normalMatrix=new T.Matrix3().getNormalMatrix(m.matrix)
   const {position,normal}=g.attributes,v=new T.Vector3(),c=m.material.color
   for(let i=0;i<position.count;i++){
    v.fromBufferAttribute(position,i).applyMatrix4(m.matrix)
    positions.push(v.x,v.y,v.z)
    v.fromBufferAttribute(normal,i).applyNormalMatrix(normalMatrix)
    normals.push(v.x,v.y,v.z);colors.push(c.r,c.g,c.b)
   }
   for(let i=0;i<(g.index?.count??position.count);i++)indices.push(base+(g.index?g.index.getX(i):i))
   node.remove(m)
  }
  const g=new T.BufferGeometry()
  for(const [k,a] of [['position',positions],['normal',normals],['color',colors]])g.setAttribute(k,new T.Float32BufferAttribute(a,3))
  g.setIndex(indices)
  mesh(node,g,armorFinish,0,0,0)
 }
 // Tapered, chamfered scales. Their pointed tips overlap the next joint.
 function scalePlate(parent,x,y,z,width,length,depth,col,turn=0){
  const key='gauntlet'+[width,length,depth]
  const g=geo(key,()=>{
   const shape=new T.Shape([[-.83,-.82],[0,-1],[.83,-.82],[1,.36],[.64,.78],[0,1],[-.64,.78],[-1,.36]].map(([u,v])=>new T.Vector2(width*u,length*v)))
   const bevel=Math.min(.002,width*.15)
   return new T.ExtrudeGeometry(shape,{depth,bevelThickness:bevel,bevelSize:bevel,bevelSegments:1})
  })
  const m=mesh(parent,g,col,x,y,z);m.rotation.z=turn
  return m
 }
 const sleeves=palettes.map((_,i)=>i?dress(cyl(wrist,0,-.231,0,.071,.134,.409,coal,18),i,1):sunSurface(cyl(wrist,0,-.231,0,.071,.134,.409,coal,20),1))
 const gloves=palettes.map(tone=>{
  const crest=group(wrist)
  for(const side of [-1,1])scalePlate(crest,.021*side,.089,.059,.003,.012,.001,tone,-side*.28)
  batch(crest)
  return crest
 })
 const shell=group(wrist)
 // Rounded palm, saddle of the thumb and a continuous bed under all four knuckles.
 oval(shell,0,.042,0,.081,.093,.042,ink)
 oval(shell,-.049,.036,-.008,.042,.057,.038,hide).rotation.z=.43
 oval(shell,-.002,.09,0,.081,.041,.033,hide)
 for(let j=0;j<3;j++){
  const y=-.047-j*.079,r=.081+j*.012
  cyl(shell,0,y,0,r-.007,r+.009,.076,enamelBlue,18)
  for(const [dy,col] of [[.027,bronze],[.036,gilt],[-.028,metal]]){
   const a=r+.002-dy*.18
   cyl(shell,0,y+dy,0,a,a+.002,.009,col,18)
  }
  for(let k=-2;k<=2;k++){
   const a=k*.55
   const plate=scalePlate(shell,r*sin(a),y,r*cos(a),.019+j*.003,.039,.004,metal)
   plate.rotation.order='YXZ';plate.rotation.y=a;plate.rotation.x=-.15
   const inset=scalePlate(shell,(r+.006)*sin(a),y,(r+.006)*cos(a),.015+j*.003,.033,.003,k%2?enamelBlue:ivory)
   inset.rotation.copy(plate.rotation)
   const ridge=mesh(shell,geo('hand-gem',()=>new T.OctahedronGeometry(1)),k%2?gilt:metal,(r+.012)*sin(a),y,(r+.012)*cos(a))
   ridge.scale.set(.006,.025,.004);ridge.rotation.copy(plate.rotation)
  }
 }
 // The wrist guard runs up the back of the hand and terminates below the knuckles.
 for(const side of [-1,1]){
  for(let j=0;j<3;j++){
   const x=side*(.052-j*.003),y=.011+j*.03
   scalePlate(shell,x,y,.031+j*.004,.021,.035,.005,bronze,-side*.56).rotation.y=side*.36
   scalePlate(shell,x,y+.003,.035+j*.004,.019,.032,.006,gilt,-side*.56).rotation.y=side*.36
   scalePlate(shell,x,y+.004,.041+j*.004,.016,.028,.005,ink,-side*.56).rotation.y=side*.36
  }
 }
 scalePlate(shell,0,.042,.048,.041,.067,.004,metal)
 scalePlate(shell,0,.042,.054,.036,.059,.004,ink)
 for(const [r,z,col] of [[.021,.061,bronze],[.018,.064,gilt],[.015,.067,ink]]){
  cyl(shell,0,.044,z,r,r,.005,col,16).rotation.x=pi/2
 }
 forgeSection(shell)
 for(let j=0;j<5;j++){
  const thumb=j===0,s=[1.13,1,.99,.93,.8][j],radius=.017*s
  const base=group(wrist,[-.063,-.054,-.016,.021,.054][j],[.037,.098,.105,.101,.09][j],thumb?-.012:0)
  const lengths=thumb?[.048,.043]:[.049,.035,.029]
  const joints=[base]
  for(let k=0;k<lengths.length;k++){
   const l=lengths[k]*[1.14,.95,1.05,.97,.84][j],r=radius*(1-k*.09),b=joints[k]
   oval(b,0,0,0,r*1.11,r*1.14,r*1.08,ink)
   cyl(b,0,l*.48,0,r*.89,r,l*.96,hide,10)
   oval(b,0,l*.96,0,r*.91,r*.91,r*.91,ink)
   // Raised dorsal plate, dark inset and central ridge. The joint folds into the open underside.
   scalePlate(b,0,l*.42,r*.64,r*.93,l*.5,.004,bronze)
   scalePlate(b,0,l*.45,r*.86,r*.9,l*.46,.003,gilt)
   scalePlate(b,0,l*.47,r*1.09,r*.69,l*.37,.003,k===2?ivory:enamelBlue)
   mesh(b,geo('hand-gem',()=>new T.OctahedronGeometry(1)),gilt,0,l*.52,r*1.35).scale.set(r*.25,l*.26,.0027)
   if(!k){
    oval(b,0,.001,r*.84,r*.99,.014,.01,metal)
    oval(b,0,.002,r*1.12,r*.72,.009,.007,ivory)
   }
   if(k===lengths.length-1){
    const cap=oval(b,0,l*.88,r*.43,r*.84,r*.98,r*.62,metal)
    cap.rotation.x=-.36
   }
   forgeSection(b)
   if(k<lengths.length-1)joints.push(group(b,0,l,0))
  }
  fingers.push(joints[1]);digits.push(joints)
 }
 function articulate(pulse){
  // Preserve a view of the dorsal plates at rest. Open from index to little finger.
  wrist.position.y+=.032
  wrist.rotation.y-=.36*(1-pulse)
  wrist.rotation.z-=.12*(1-pulse)
  wrist.rotation.x+=.15+.23*pulse
  for(let j=0;j<5;j++){
   const [base,middle,tip]=digits[j]
   const flex=Math.max(.04,Math.min(1.4,-middle.rotation.x))
   const release=Math.min(1,Math.max(0,pulse*1.32-j*.069))
   if(!j){
    base.rotation.set(-.22-.38*flex,.3+.21*flex,1.23+.17*release)
    middle.rotation.x=-.18-.54*flex
   }else{
    base.rotation.set(.16-.26*flex+.16*release-.043*j,(j-2.5)*.055,(2.45-j)*(.159+.073*release))
    middle.rotation.x=-flex*(.82+j*.05)
    tip.rotation.x=-.1-.55*flex+.066*release
   }
  }
 }
 let focus=group(hands),energy=glow(focus,0,0,0,.48,sun)
 let core=oval(focus,0,0,0,.03,.03,.03,0xfff2d5,true)
 for(let j=0;j<3;j++){let m=ring(focus,0,0,0,.068+.014*j,sun,.002);m.material=m.material.clone();bands.push(m)}
  // Keep a fixed pool of luminous cast trails and contact sparks.
 const trails=[],bolts=new T.Group()
 scene.add(bolts)
 for(let i=0;i<12;i++){
  let beam=cyl(bolts,0,0,0,.013,.004,1,ivory,5,true)
  beam.material=beam.material.clone();beam.material.transparent=true;beam.material.depthWrite=false
  let head=glow(bolts,0,0,0,.45,sun)
  let shards=Array.from({length:7},()=>glow(bolts,0,0,0,.14,sun))
  trails.push({beam,head,shards,at:-5,shot:0})
 }
 const up=new T.Vector3(0,1,0)
 function castTrails(w,p,t){
  for(let [i,f] of trails.entries()){
   let q=w.players[i],{head,beam,shards}=f
   if(q&&q.shot!==f.shot&&q.flash&&[1,2,5,8].includes(q.h)){
    f.at=(q===p||dist(p,q)<9||q.target===id)?t:-5;f.shot=q.shot
    let u=cos(q.a),v=sin(q.a),d=q.beam??6
    let start=new T.Vector3(q.x+u*.46-v*.31,1.23+q.lift,q.y+v*.46+u*.31)
    let end=new T.Vector3(q.x+u*d,Math.max(.05,1.42+q.lift+d*Math.tan(q.pitch)),q.y+v*d)
    f.color=q.amount>0?0x69ffbc:tones[q.h]
    beam.material.color.setHex(f.color)
    let delta=end.clone().sub(start);beam.scale.y=delta.length()
    beam.quaternion.setFromUnitVectors(up,delta.normalize());beam.position.lerpVectors(start,end,.5)
    head.position.copy(end);head.material=materialForLight(f.color)
   }
   let age=t-f.at
   beam.visible=age<.056&&!!q&&q!==p;beam.material.opacity=1-age/.1
   head.visible=age<.21
   if(head.visible)head.scale.setScalar(.56*(1-age/.21))
   shards.forEach((m,j)=>{
    m.visible=age<.15&&j<2
    if(!m.visible)return
    m.material=head.material;m.position.copy(head.position)
    m.position.x+=sin(5*j)*age*1.55;m.position.z+=cos(5*j)*age*1.55
    m.position.y+=age*(j%4-1)-age*age*4;m.scale.setScalar(.174*(1-age/.26))
   })
  }
 }
 const guard=group(hands),rod=group(hands),flames=group(hands)
 const aegis=crest(guard,true)
 // Replace the small painted boss with the same solar relief carried by the court.
 const faceplate=aegis.children.find(m=>m.material===sunPlate)
 // The chord across a bent panel sits inside the enamel. Bring the boss
 // forward so grazing views cannot expose a wedge of the backing plate.
 const shieldPosition=faceplate.geometry.attributes.position
 shieldPosition.setZ(0,.126)
 faceplate.geometry.computeVertexNormals()
 const shieldUV=faceplate.geometry.attributes.uv
 for(let i=0;i<shieldUV.count;i++)
  shieldUV.setXY(i,(shieldUV.getX(i)-.51)/.49,(shieldUV.getY(i)-.01)/.49)
 faceplate.material=new T.MeshStandardMaterial({map:dawn,bumpMap:dawn,bumpScale:.006,metalness:.36,roughness:.36,side:T.DoubleSide})
 const bossGlow=glow(guard,0,.065,.195,.22,sun)
 // Reuse the curved crest fan in the hand scene. Its rim stays legible
 // without writing depth or hiding the world under an opaque shield.
 const screenGeometry=faceplate.geometry.clone()
 const radius=new Float32Array(shieldPosition.count).fill(1)
 radius[0]=0
 screenGeometry.setAttribute('rim',new T.BufferAttribute(radius,1))
 const screenMaterial=new T.ShaderMaterial({
  transparent:true,depthWrite:false,side:T.DoubleSide,forceSinglePass:true,
  uniforms:{impact:{value:1}},
  vertexShader:`
   attribute float rim;
   varying float r;
   varying vec2 panel;
   void main(){
    r=rim;
    panel=position.xy;
    gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
   }`,
  fragmentShader:`
   varying float r;
   varying vec2 panel;
   uniform float impact;
   void main(){
    vec2 uv=panel*17.;
    vec2 grid=vec2(1.,1.73205);
    vec2 a=mod(uv,grid)-grid*.5;
    vec2 b=mod(uv+grid*.5,grid)-grid*.5;
    vec2 cell=abs(dot(a,a)<dot(b,b)?a:b);
    float hex=max(cell.x,dot(cell,vec2(.5,.866025)));
    float line=smoothstep(.46,.5,hex);
    float edge=smoothstep(.982,.998,r)+.5*(1.-smoothstep(.001,.007,abs(r-.953)));
    float wave=(1.-smoothstep(.0,.12,abs(r-impact*1.45)))*(1.-impact);
    float alpha=.052+.1*line+.17*pow(r,9.)+.7*edge+.32*wave;
    vec3 tint=mix(vec3(.08,.76,1.),vec3(.7,1.,1.),min(edge+wave,1.));
    gl_FragColor=vec4(tint,min(alpha,.94));
   }`
 })
 const field=new T.Mesh(screenGeometry,screenMaterial)
 field.scale.setScalar(.97)
 guard.add(field)
 cyl(rod,0,-.43,0,.021,.016,.97,metal)
 const haloStart=rod.children.length
 for(let r of [.06,.086,.107])ring(rod,0,.078,0,r,r>.08?metal:mint,.005)
 glow(rod,0,.078,0,.29,mint);oval(rod,0,.078,0,.022,.048,.022,mint,true)
 const halo=rod.children.slice(haloStart)
 /*FOCUS*/
 for(let i=0;i<15;i++)glow(flames,0,0,0,.042,fire)
 const lamp=new T.PointLight(sun,0,2.2,2)
 hands.add(lamp)
 // On-demand close-up. Use the same renderer, mesh and motion as a match.
 const dialog=document.querySelector('#portrait'),preview=document.querySelector('#preview')
 const inspect=document.querySelector('#inspect'),spin=document.querySelector('#spin')
 const pose=document.querySelector('#pose'),freeze=document.querySelector('#freeze'),zoomBtn=document.querySelector('#distance')
 let portraitRig,stage,lens,frameId,playhead=0,paused=false,wide=false,then=0
 // Coalesce changes while paused. Drawing the same frame caused a GPU readback
 // every refresh, even when no pose, texture or camera changed.
 function refreshPortrait(){
  if(dialog.open && frameId==null)frameId=requestAnimationFrame(drawPortrait)
 }
 function drawPortrait(now){
  frameId=null
  if(!dialog.open)return
  if(!paused)playhead+=Math.min(.1,(now-then)/1000)
  then=now
  const u=playhead%1.75,name=pose.value,run=name==='Run'
  performVael(portraitRig,{clock:playhead,phase:playhead/.75%1,speed:run?3.4:0,forward:1,side:0,air:0,jump:0,
   guard:name==='Guard'?.85+.15*Math.sin(4*playhead):0,
   swing:name==='Sweep'?Math.min(1,u/.88):0,pitch:0,fall:0,
   impact:name==='Impact'?easeWindow(u,.24,.33)*(1-easeWindow(u,.33,.76)):0})
  portraitRig.body.rotation.y=Number(spin.value)*pi/180
  const y=wide?1.02:1.66
  lens.position.set(0,y,wide?3.93:1.08);lens.lookAt(0,y,0)
  renderer.autoClear=true;renderer.info.reset();renderer.render(stage,lens)
  preview.getContext('2d').drawImage(renderer.domElement,0,0,1280,720)
  if(!paused)refreshPortrait()
 }
 inspect.hidden=false
 inspect.onclick=()=>{
  if(!stage){
   stage=new T.Scene();stage.background=new T.Color(0x111e33)
   lens=new T.PerspectiveCamera(34,16/9,.015,10)
   const fill=new T.HemisphereLight(0xfff6ef,0xb7cefc,1.47)
   const main=new T.DirectionalLight(0xffebd1,2.25),edge=new T.DirectionalLight(0x8fc9ff,3.2)
   main.position.set(4,5,6);edge.position.set(-5,2,-3)
   stage.add(fill,main,edge)
   portraitRig=makeBody(0,stage)
  }
  dialog.showModal();renderer.shadowMap.enabled=false
  renderer.setSize(1280,720,false);preset=null
  then=performance.now();refreshPortrait()
 }
 dialog.onclose=()=>{if(!dialog.open){cancelAnimationFrame(frameId);frameId=null}}
 document.querySelector('#leave').onclick=()=>dialog.close()
 pose.onchange=()=>{playhead=paused?({Sweep:.25,Impact:.33,Idle:1.2}[pose.value]??.42):0;refreshPortrait()}
 freeze.onclick=()=>{paused=!paused;freeze.textContent=paused?'Play':'Pause';then=performance.now();refreshPortrait()}
 zoomBtn.onclick=()=>{wide=!wide;zoomBtn.textContent=wide?'Face':'Full body';refreshPortrait()}
 spin.oninput=refreshPortrait
 preview.onpointerdown=e=>preview.setPointerCapture(e.pointerId)
 preview.onpointermove=e=>{if(preview.hasPointerCapture(e.pointerId)){spin.value=+spin.value+e.movementX*.45;refreshPortrait()}}
// Per-hero attack poses. The camera stays independent of the hands.
const motion=[
 [0,0,0,0,0,0],[-.014,.035,.062,.24,-.08,.15],
 [-.11,.084,-.06,.45,.32,-.46],[-.25,-.07,-.105,-.32,-.82,.68],
 [.105,.04,-.09,.28,-.4,-.54],[-.14,.02,-.05,.3,.2,.84],
 [-.045,-.06,.055,.58,-.32,.19],[-.35,.086,-.048,.12,-.93,-.8],
 [-.065,.1,-.02,.24,.68,.36]
]
function animateCast(p,t,pulse,cycle,simTime){
 if(!p.h)solarEdge.children[0].material.emissive?.setHex(p.counterUntil>simTime?0x643100:0)
 const [x,y,z,rx,ry,rz]=motion[p.h]
 const phase=p.h===7||p.h===3?Math.sin(cycle*pi)*Math.sin((cycle-.18)*pi):pulse
 const lift=p.wind?(.5-p.wind)*.33:0
 // Bias the hand toward the direction of a cast without steering the camera.
 const brace=Math.sin(Math.PI*Math.min(1,(p.wind||0)*2))
 if(!p.h){
  guard.position.y+=brace*.095
  guard.rotation.z+=brace*.26
  wrist.rotation.z-=.37*brace
 }else if(p.h===1){
  wrist.rotation.x+=.11*Math.sin(cycle*pi*2)
 }else if(p.h===2){
  rod.rotation.z+=brace*.38
  fingers.forEach((f,i)=>f.rotation.x+=(p.active?.3:0)+.09*sin(i+t*6))
 }
 const r=p.secondary?Math.sin(Math.min(1,(kits[p.h][2]-p.secondary)*2.6)*pi):0
 const twist=p.h%2?1:-1
 const dx=x*phase-.082*r,dy=y*phase+lift+.06*r,dz=z*phase
 for(const m of [wrist,focus]){m.position.x+=dx;m.position.y+=dy;m.position.z+=dz}
 wrist.rotation.x+=rx*phase+lift*2
 wrist.rotation.y+=ry*phase
 wrist.rotation.z+=rz*phase+twist*r*.48
 if(p.h===4)wrist.rotation.z+=(p.shot%2?1:-1)*pulse*.42
 if(p.h===5)rod.rotation.z-=pulse*.26
 if(p.h===8)rod.rotation.z+=pulse*.18
 fingers.forEach((f,i)=>f.rotation.x+=r*.38+lift*2+phase*(i-2)*.05)
}
const sigils=[]
function fieldsView(w,p,t){
 for(let i=0;i<Math.max(w.players.length,sigils.length);i++){
  const q=w.players[i]
  const zone=q&&w.n===5&&!w.forge&&q.secondary&&(q.h===3||q.h===6)
  const on=q&&!q.dead&&(q.wind||q.ult||zone)
  if(!on||(!q.wind&&q.ult&&[1,4,7].includes(q.h))){if(sigils[i])sigils[i].visible=false;continue}
  const sig=sigils[i]??=mesh(scene,new T.RingGeometry(.979,1,56),sun,0,0,0,true)
  sig.visible=true;sig.rotation.x=-pi/2
  const rad=q.wind||q.ult?[5,1,6,5,1,5,6,4.6,7][q.h]:tankControl[q.h].radius
  const scale=q.wind?1-q.wind*1.48:1
  sig.position.set(q.x,.06+floorAt(w.forge,q.x,q.y,w.n),q.y)
  sig.scale.setScalar(rad*scale)
  sig.material=material(q.wind?0xffdb83:q.team!==p.team?0xff524d:tones[q.h],true)
 }
}
 // Attach a compact health mark to visible heads. Resolve collisions in screen pixels,
 // with priority for windups and injured allies. Never reveal a marker through cover.
 const markerPoint=new T.Vector3(),markersInView=[],placed=[]
 function teamMarkers(w,p){
  function rect(x,y,width,height,color){g.fillStyle=color;g.fillRect(x,y,width,height)}
  markersInView.length=placed.length=0
  if(p.dead||keys.Tab)return
  blocks=courtBlocks(w.forge,w.n)
  for(const q of w.players){
   if(q===p||q.dead)continue
   const friend=p.team===q.team,d=dist(p,q)
   if(d<.85||!sight(p,q))continue
   markerPoint.set(q.x,2.13+q.lift,q.y).project(cam)
   if(markerPoint.z>1||markerPoint.z< -1||Math.abs(markerPoint.x)>.98)continue
   const x=Math.round(640*(1+markerPoint.x)),y=Math.max(20,Math.round(360*(1-markerPoint.y)))
   if(y>614||markerPoint.y>1.6)continue
   const hp=q.hp/heroes[q.h][4],critical=friend&&hp<.45&&role(p.h)===2
   const priority=(q.wind?80:0)+(critical?40:0)+(friend?0:5)-d
   markersInView.push({x,y,q,hp,critical,friend,priority})
  }
  markersInView.sort((a,b)=>b.priority-a.priority)
  g.save()
  for(const m of markersInView){
   const {x,q,friend,critical,hp}=m
   let y=m.y
   for(let j=0;j<placed.length;j++){
    const overlap=placed.find(other=>Math.abs(other.x-x)<66&&Math.abs(other.y-y)<18)
    if(!overlap)break
    y=overlap.y-19
   }
   if(y<16||m.y-y>48||Math.abs(x-640)<254&&y<155||showStats&&x<368&&y<105)continue
   if(Math.abs(x-640)<50&&Math.abs(y-360)<18)continue
   const tone=q.wind?'#ffd56f':critical?'#72ffd4':friend?'#57e1ff':'#ff6e5e'
   if(y!==m.y)rect(x-1,y+4,2,m.y-y,'#102034b0')
   placed.push({x,y,uid:q.uid})
   rect(x-29,y-4,58,8,'#081423ed')
   rect(x-27,y-2,Math.max(1,Math.round(hp*54)),4,tone)
   if(q.wind)rect(x-27,y+5,54*q.wind*2,2,tone)
   // Ally cross and enemy downward wedge also work without hue.
   g.fillStyle=tone;g.strokeStyle='#081423';g.lineWidth=2
   g.beginPath()
   if(friend){
    g.moveTo(x-4,y-12);g.lineTo(x+4,y-12);g.lineTo(x+4,y-8);g.lineTo(x-4,y-8);g.closePath()
    g.stroke();g.fill()
    rect(x-2,y-15,4,10,tone)
   }else{
    g.moveTo(x-6,y-13);g.lineTo(x+6,y-13);g.lineTo(x,y-6);g.closePath()
    g.stroke();g.fill()
   }
  }
  g.restore()
  renderStats.markers=placed
 }
 const carry={}
 const actors=new Map(),projectiles=[]
 let directional=false,layoutForge=false,units=[],pulse=0,lastTime=0,guardEase=0
 function render(w,p,a,preparing=false){
 if(preset!==presets[quality.value])configure()
 let forge=+!!w.forge,t=performance.now()*.001,dt=Math.min(.08,t-lastTime);lastTime=t
 directional=!forge&&w.n===5
 layoutForge=!!forge
 const layout=forge?1:w.n===5?2:0
 if(!levels[layout])levels[layout]=level(forge,w.n)
 levels.forEach((l,i)=>l.visible=i===layout)
 const [width,depth]=courtSize(forge,w.n)
 floor.scale.set(width/36,depth/26,1)
 shades[layout].material.opacity=preset[1]?.39:1
 hemi.color.setHex(forge?0xffac7c:0xffede4);rim.color.setHex(forge?0xff6633:0x8fdaff)
 horizon.position.set(p.x,13,p.y);horizon.rotation.y=forge?1.18:0
 skyMat.color.setHex(forge?0xff9066:0xffffff)
 const grip=carryPose(carry,p,a,dt,floorAt(w.forge,p.x,p.y,w.n))
 const stride=grip.stride*sin(grip.phase)
 const lean=grip.side,drop=grip.drop,air=grip.air
 shake*=Math.exp(-dt*12)
 if(quality.value==="competitive"||quality.value==="low")shake=0
 const zoom=verticalFov
 cam.fov+=(zoom-cam.fov)*(1-Math.exp(-dt*17));cam.updateProjectionMatrix()
 cam.position.set(p.x,1.42+p.lift,p.y)
 cam.lookAt(p.x+cos(a),cam.position.y+Math.tan(pitch+shake*sin(73*t)),p.y+sin(a));cam.rotateZ(shake*cos(67*t));cam.updateMatrixWorld()
 frustum.setFromProjectionMatrix(projection.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse))
 fieldsView(w,p,t)
 castTrails(w,p,t)
 for(let j=0;j<Math.max(projectiles.length,w.bolts?.length||0);j++){
  const b=w.bolts?.[j]
  const o=projectiles[j]??=mesh(scene,new T.OctahedronGeometry(.105),mint,0,0,0,true)
  o.visible=!!b
  if(b){o.position.set(b.x,b.z,b.y);o.material=material(tones[b.h],true);o.rotation.y=t*12}
 }
 objective.scale.set(w.radius,1,w.radius)
 border.material.color.setHex(!w.zone?sun:w.zone===3?0xffce66:w.zone===p.team+1?0x53deef:0xff6251)
 disc.material.color.copy(border.material.color)
 for(let j=1;j<dust.length;j+=3)dust[j]=(dust[j]+dt*(forge?.82:.32))%7
 motes.attributes.position.needsUpdate=true
 // A new match can have fewer participants or a different hero in a slot.
 units.slice(w.players.length).forEach(o=>o.update({dead:1},p,t,dt))
 w.players.forEach((q,i)=>{
 if(units[i]?.h!==q.h){
  units[i]?.update({dead:1},p,t,dt)
  const k=i*10+q.h
  if(!actors.has(k))actors.set(k,{h:q.h,update:figure(q.h)})
  units[i]=actors.get(k)
 }
 let item=units[i]
 item.update(q,p,t,dt,w.time)
 })
 let age=localCast?t-localCast*.001:1,cycle=Math.max(0,Math.min(1,age/heroes[p.h][7]))
 const {load,reach,follow}=sweepPose(cycle)
 pulse=p.h?sin(Math.sqrt(cycle)*pi):reach
 guardEase+=((p.blocking?2.35:(p.h===0||p.h===6)&&p.active?1:0)-guardEase)*(1-Math.exp(-dt*20))
 const recoil=!p.h&&!p.dead?vaelContact(localCast,feedback.impactAt,t*1000):0
 const blockKick=p.blocking&&p.blockHit?Math.exp(-Math.max(0,w.time-p.blockHit)*17):!p.h&&p.active&&feedback.veil?Math.exp(-Math.max(0,t*1000-(feedback.damage??-1000))*.019):0
 let color=tones[p.h],sweep=p.h===0?reach*(.44-.31*sampleTake('sweep',cycle)[8])+.27*follow-.14*load:0,bob=.009*stride+.004*sin(t*2)-.028*drop-.018*air
 // Move each grip and its attachments together without offsetting aim.
 const sway=-.029*lean+.008*grip.stride*sin(grip.phase*.5)
 const projecting=p.blocking||p.active&&p.h===0||guardEase>.35
 field.visible=!!projecting
 aegis.visible=bossGlow.visible=!projecting
 screenMaterial.uniforms.impact.value=p.blockHit?Math.min(1,Math.max(0,(w.time-p.blockHit)/.32)):1
 guard.visible=p.h===0;rod.visible=role(p.h)===2;flames.visible=p.h===1
 guard.position.set(-.83+.16*guardEase-.034*blockKick,-.56+bob+.044*sweep+.046*guardEase+.14*Math.max(0,guardEase-1),-.793+.061*blockKick)
 guard.rotation.set(-.31,.58-.22*Math.max(0,guardEase-1)+.26*sweep+.14*blockKick,.11)
 rod.position.set(-.488+.031*pulse,-.275+bob,-.665);rod.rotation.z=.17+.037*sin(t*2)
 sleeves.forEach((s,i)=>{s.visible=i===role(p.h);gloves[i].visible=i===p.h})
 wrist.position.set(.351-pulse*.044-sweep*.54,-.291+bob+.066*sweep-.047*load-.034*follow,-.486-pulse*.086+.062*recoil)
 wrist.rotation.set(-.71-pulse*.58,.28-sweep*.85,-.48+pulse*.31+.21*follow-.19*load)
 fingers.forEach((j,i)=>j.rotation.x=-.63+pulse*.46+.07*sin(3*t+i))
 focus.position.set(.282-pulse*.055-sweep*.54,-.195+bob+.064*sweep-.047*load-.034*follow,-.666+.062*recoil)
 animateCast(p,t,pulse,cycle,w.time)
 if(!p.h){
  // Recover below the strike line and keep the carried light with the glove.
  for(const part of [wrist,focus]){
   part.position.x+=.032*recoil
   part.position.y+=.018*recoil-.026*follow
   part.position.z+=.016*follow
  }
  wrist.rotation.x+=.14*recoil-.09*follow
  wrist.rotation.z+=.16*follow-.19*recoil
  guard.rotation.z-=.065*recoil
 }
 wrist.position.x+=sway;focus.position.x+=sway
 wrist.rotation.z+=.095*lean
 wrist.rotation.x+=.12*air-.1*drop
 guard.position.x+=sway*.65;guard.rotation.z+=.054*lean
 rod.position.x+=sway;rod.position.y+=bob;rod.rotation.z+=.078*lean
 lamp.color.setHex(color);lamp.position.copy(focus.position);lamp.position.z+=.08;lamp.intensity=.029+.088*pulse
 energy.material=materialForLight(color);energy.scale.setScalar(.27+pulse*.24)
 core.scale.setScalar(.019+.003*sin(5*t)+.018*pulse)
 flames.position.copy(focus.position)
 flames.children.forEach((m,i)=>{let u=(t*1.6+i*.381)%1;m.position.set(sin(i*9+u*5)*.044,u*.154-.039,cos(i*7+u*5)*.035);m.scale.setScalar((1-u)*.117)})
 bands.forEach((m,i)=>{m.rotation.set(p.h===1?t*(i+1):.14*cos(t+i),p.h===1?t+i:.42*sin(t+i),0);m.material.color.setHex(color);m.scale.setScalar(.68+pulse*.28)})
 animateDevice(p,t,pulse,cycle)
 const query=showStats&&!preparing?beginTiming():null
  renderer.info.reset();renderer.autoClear=true;renderer.render(scene,cam);renderer.autoClear=false;renderer.clearDepth();renderer.render(hands,eye)
 if(query){gl.endQuery(timer.TIME_ELAPSED_EXT);pending.push(query)}
 if(preparing)return
 Object.assign(renderStats,renderer.info.render)
 if(layered&&menu.hidden)g.clearRect(0,0,1280,720)
 else g.drawImage(renderer.domElement,0,0,1280,720)
 if(pulse||p.active||p.blocking||p.wind||p.secondary||p.ult)effects(p,color,t,pulse,cycle)
 teamMarkers(w,p)
 }
 // Exercise both sides of translucent materials and all three detail tiers before
 // the round clock starts. Only the preview copies receive casts and movement.
 render.prepare=(state,slot)=>{
  const started=performance.now()
  const group=state.players.map(q=>({...q,x:0,y:0,a:Math.PI,active:1,wind:.25,shot:-1,beam:1.5,flash:.09}))
  const camera=group[slot]
  camera.x=-9
  const previewState={...state,players:group,bolts:[{x:0,y:0,z:1,h:4}]}
  for(const distance of [12,5.7,2.5]){
   for(const q of group)if(q!==camera){
    q.x=camera.x+distance
    q.y=(q.uid%5-2)*.72
   }
   render(previewState,camera,0,true)
  }
  render.resetActors(camera)
  for(const f of trails){f.at=-5;f.shot=0}
  guardEase=lastTime=0;carry.hero=-1
  renderStats.prepareMs=performance.now()-started
 }
 render.resetActors=camera=>{
  for(const item of units)item.update({dead:1},camera,0,0)
 }
 return render
 function materialForLight(color){
 if(!mats.has('glow'+color)){let light=glow(scene,0,0,0,1,color);scene.remove(light)}
 return mats.get('glow'+color)}
 function effects(p,color,t,pulse,cycle){
 g.save();g.globalCompositeOperation='lighter';g.lineWidth=3
 g.strokeStyle=g.shadowColor='#'+color.toString(16).padStart(6,'0');g.shadowBlur=14
 if(p.wind||p.ult||p.secondary){
  const n=[6,8,5,4,3,7,6,9,5][p.h],r=p.wind?40+90*p.wind:p.ult?97:68
  g.save();g.translate(640,360);g.rotate(t*(p.h%2?-1:1)*.54)
  g.globalAlpha=p.wind?.88:p.ult?.5:.25;g.lineWidth=p.wind?3:1.6
  for(let i=0;i<n;i++){
   g.rotate(tau/n);g.beginPath();g.moveTo(r,-7);g.lineTo(r+(role(p.h)===0?3:10),0);g.lineTo(r,7)
   if(role(p.h)===2)g.closePath()
   g.stroke()
  }
  g.restore()
 }
 if(pulse>.12){g.globalAlpha=pulse*.32;g.beginPath()
 if(!p.h){g.lineWidth=2+3*pulse
 const confirmed=localCast&&feedback.impactAt>=localCast&&feedback.impactAt-localCast<=270
 g.strokeStyle=g.shadowColor=confirmed?'#ffbe56':'#70e8ff'
 const travel=easeWindow(cycle,.06,.47)
 g.ellipse(640,215,358,210,-.12,.22+travel*1.45,.62+travel*2.23)}
 else {g.moveTo(905-pulse*52,466);g.quadraticCurveTo(746,360+sin(t*50)*32,640,360)}
 g.stroke()}
 if(p.active||p.blocking){
 g.globalAlpha=.09
 if(p.h===1)for(let j=0;j<12;j++){
 let a=j*2.4,r=290+((j*81+t*1200)%380);g.beginPath();g.moveTo(640+r*cos(a),360+r*sin(a));g.lineTo(640+1.43*r*cos(a),360+1.43*r*sin(a));g.stroke()
 }else{
 edgeTint(g.strokeStyle,265,665,1)
 for(let j=0;j<2;j++){g.beginPath();g.ellipse(640,360,575+j*13,331+j*13,0,0,tau);g.stroke()}
 }}
 g.restore()
 }
}
let pitch=0,court3=null
if(!url.searchParams.has('classic'))import('https://cdn.jsdelivr.net/npm/three@0.171.0/build/three.module.min.js').then(t=>court3=buildCourt(t)).catch(e=>console.warn('Classic renderer active',e))
