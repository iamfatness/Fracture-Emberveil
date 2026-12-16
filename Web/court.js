 // The stone and enamel atlas stays in the offline build. Split after decoding
 // to keep separate mip chains and avoid bleed at the repeat boundaries.
 function panel(repeat=1){
  const c=document.createElement('canvas')
  c.width=c.height=512
  const ctx=c.getContext('2d')
  ctx.fillStyle='#374358';ctx.fillRect(0,0,512,512)
  const map=new T.CanvasTexture(c)
  map.colorSpace=T.SRGBColorSpace;map.anisotropy=4
  map.wrapS=map.wrapT=T.RepeatWrapping;map.repeat.set(repeat,repeat)
  return map
 }
 const paving=panel(),masonry=panel(),dawn=panel(),dusk=panel()
 paving.repeat.set(9,7)
 const atlasImage=new Image()
 atlasImage.onload=()=>{
  const half=atlasImage.width/2
  for(const [i,map] of [paving,masonry,dawn,dusk].entries()){
   const ctx=map.image.getContext('2d')
   ctx.imageSmoothingQuality='high'
   ctx.drawImage(atlasImage,(i%2)*half+2,(i>>1)*half+2,half-4,half-4,0,0,512,512)
   map.needsUpdate=true
  }
  renderStats.courtReady=true
 }
 atlasImage.src='COURTATLAS'
 const ashlar=new T.MeshStandardMaterial({map:masonry,bumpMap:masonry,bumpScale:.036,roughness:.78,color:0xd5e1fa})
 const seal=[dusk,dawn].map(map=>new T.MeshStandardMaterial({map,bumpMap:map,bumpScale:.028,roughness:.45,metalness:.19,emissiveMap:map,emissive:0x555768}))
 const floorMat=new T.MeshStandardMaterial({map:paving,bumpMap:paving,bumpScale:.022,roughness:.59,metalness:.11,color:0xc2c6dc})
 const floor=mesh(scene,new T.PlaneGeometry(36,26),floorMat,0,0,0)
 floor.rotation.x=-pi/2;floor.receiveShadow=true
 // Soft baked occlusion hugs corners even on presets without a shadow map.
 const contactInk=texture(128,(ctx,s)=>{
  const d=ctx.createRadialGradient(64,64,0,64,64,64)
  d.addColorStop(0,'#080817fa');d.addColorStop(.42,'#0c0a20a1');d.addColorStop(.76,'#110a241f');d.addColorStop(1,'#110a2400')
  ctx.fillStyle=d;ctx.fillRect(0,0,s,s)
 })
 const groundInk=new T.MeshBasicMaterial({map:contactInk,transparent:true,opacity:.86,depthWrite:false})
 function contact(parent,x,z,w,d){
  let m=mesh(parent,geo('plane',()=>new T.PlaneGeometry()),groundInk,x,.029,z)
  m.scale.set(w,d,1);m.rotation.x=-pi/2
  return m
 }
 // Leave the collision silhouette untouched. Recessed panels, hood mouldings,
 // pier feet and graduated buttresses catch rim light at different heights.
 function pierDetail(b,x,z,w,d,h){
  const cool=z<0,trim=cool?0x929fb7:0xb48147
  const relief=seal[+!cool]
  contact(b,x,z,w+2.6,d+2.8)
  for(const sign of [-1,1]){
   for(const axis of [0,1]){
    const span=axis?w:d,face=group(b,x+(axis?0:sign*w*.5),0,z+(axis?sign*d*.5:0))
    face.rotation.y=axis?(sign<0?pi:0):sign*pi/2
    const wide=span>2.2
    const width=Math.min(span-.29,1.39)
    const plaque=wide?1.18:Math.min(.84,width-.13)
    const body=wide?0x19283e:cool?0x17334a:0x312536
    box(face,0,1.65,.016,width,2.6,.055,body)
    if(wide&&!axis){
     box(face,0,1.81,.056,plaque+.055,plaque+.055,.04,trim)
     const m=mesh(face,geo('relief',()=>new T.PlaneGeometry()),relief,0,1.81,.082)
     m.scale.set(plaque,plaque,1)
    }else{
     box(face,0,1.66,.053,width-.14,1.9,.043,ashlar)
     const shard=geo('facet',()=>new T.OctahedronGeometry(1))
     const tint=cool?0x89d3eb:0xffbf70
     const h=wide?.49:.34
     mesh(face,shard,trim,0,1.71,.105).scale.set(.197,h+.16,.075)
     mesh(face,shard,tint,0,1.71,.14,true).scale.set(.094,h,.083)
     for(const k of [-1,1])
      box(face,k*.205,1.71,.1,.019,1.14,.032,trim)
    }
    for(const k of [-1,1]){
     const u=k*(width/2-.038)
     box(face,u,1.64,.057,.037,2.59,.068,trim)
     box(face,k*width*.245,2.67,.073,width*.54,.052,.085,trim).rotation.z=-k*.45
     box(face,k*(span/2-.15),.49,.052,.25,.68,.148,coal)
     box(face,k*(span/2-.15),.8,.061,.26,.063,.173,trim)
     if(wide){
      const col=k*(span*.5-.41)
      box(face,col,1.48,.047,.24,2.29,.12,coal)
      box(face,col,1.67,.111,.043,1.8,.022,trim)
      box(face,col,.61,.13,.31,.49,.15,ashlar)
     }
    }
    const gem=mesh(face,geo('facet',()=>new T.OctahedronGeometry(1)),trim,0,2.79,.12)
    gem.scale.set(.115,.205,.103)
    box(face,0,.65,.063,.037,.53,.054,trim)
    face.updateMatrix()
    for(const obj of [...face.children]){obj.applyMatrix4(face.matrix);b.add(obj)}
    b.remove(face)
   }
  }
  for(const [y,depth,r,mat] of [[.17,.29,.16,ashlar],[.33,.064,.175,trim],[h-.39,.13,.11,coal],[h-.3,.052,.18,trim],[h-.14,.22,.22,ashlar],[h+.02,.055,.28,trim],[h+.103,.118,.12,coal]])
   box(b,x,y,z,w+r,depth,d+r,mat)
 }
 // Bake the sun projection and soften contact edges once per layout. All
 // presets share the same light direction and cover footprints.
 function courtyardShade(root,n,forge){
  const map=texture(1024,(ctx,s)=>{
   ctx.scale(s/36,s/26);ctx.translate(18,13)
   ctx.fillStyle='#11122b'
   const shade=(x,z,w,d,h)=>{
    ctx.beginPath()
    const dx=h*13/22,dz=h*11/22
    ctx.moveTo(x-dx,z-dz);ctx.lineTo(x+w-dx,z-dz)
    ctx.lineTo(x+w,z);ctx.lineTo(x+w,z+d);ctx.lineTo(x,z+d);ctx.lineTo(x-dx,z+d-dz);ctx.closePath();ctx.fill()
   }
   ctx.globalAlpha=.49;ctx.filter='blur(4px)'
   for(const [x,z,x2,z2] of courtBlocks(forge,n))shade(x,z,x2-x,z2-z,x2-x>5||z2-z>5?1.35:3.25)
   ctx.globalAlpha=.32;ctx.filter='blur(8px)'
   for(const [x,z,x2,z2] of courtBlocks(forge,n))ctx.fillRect(x-.24,z-.24,x2-x+.48,z2-z+.48)
   ctx.globalAlpha=.32;ctx.filter='blur(3px)'
   for(const [x,z,w,d,h] of terraces(forge))shade(x-w/2,z-d/2,w,d,h)
   for(let j=-6;j<=6;j++)shade(j*3-.37,13,.74,.75,5.45)
   for(let j=-4;j<=4;j++)if(j)shade(18,j*3-.37,.73,.74,4.45)
  })
  const plane=mesh(root,new T.PlaneGeometry(36,26),new T.MeshBasicMaterial({map,transparent:true,depthWrite:false}),0,.009,0)
  plane.rotation.x=-pi/2;plane.renderOrder=-3
  return plane
 }
 function gallery(b,s,axis){
  const wall=group(b,axis?0:s*18.65,0,axis?s*13.65:0)
  if(!axis)wall.rotation.y=pi/2
  const count=axis?4:3
  for(let j=-count;j<=count;j++){
   if(!axis&&!j)continue
   const x=j*4.4,h=(axis?5.25:4.15)+(Math.abs(j)%2)*1.24
   box(wall,x,h/2,0,.94,h,.98,ashlar)
   for(const sign of [-1,1]){
    cyl(wall,x+.4*sign,h*.49,0,.24,.32,h*.98,coal,8)
    box(wall,x,h*.51,sign*.51,.47,h*.72,.05,0x143856)
    box(wall,x,h*.5,sign*.55,.045,h*.62,.04,metal)
   }
   for(const y of [1.57,h-.41,h])box(wall,x,y,0,1.43,.12,1.23,metal)
   box(wall,x,h-.2,0,1.38,.29,1.17,ashlar)
   cyl(wall,x,h+.51,0,.43,.84,1.04,coal,4).rotation.y=pi/4
   cyl(wall,x,h+1.76,0,.026,.43,1.62,metal,5)
   if(j===count||(!axis&&j===-1))continue
   const y=axis?3.68:2.84
   for(const k of [-1,1]){
    for(let i=0;i<7;i++){
     const a=(i+.5)*pi/19
     const u=x+2.2+k*(2.28*cos(a)-.13),v=y+2.72*sin(a)
     box(wall,u,v,0,.44,.51,.77,ashlar).rotation.z=k*a
     box(wall,u-.21*k*cos(a),v-.21*sin(a),0,.067,.473,.82,metal).rotation.z=k*a
    }
   }
   box(wall,x+2.2,y+2.54,0,1.65,.39,.84,ashlar)
   mesh(wall,geo('facet',()=>new T.OctahedronGeometry(1)),metal,x+2.2,y+2.47,0).scale.set(.29,.68,.65)
  }
  wall.updateMatrix()
  for(const obj of [...wall.children]){obj.applyMatrix4(wall.matrix);b.add(obj)}
  b.remove(wall)
 }
