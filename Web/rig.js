 // Build bind-pose vertices once, then skin armor and cloth on the GPU.
 function joint(parent,x=0,y=0,z=0){
  let bone=new T.Bone();bone.position.set(x,y,z);parent.add(bone);return bone
 }
 function bakeRig(body){
  body.updateWorldMatrix(true,true)
  let bones=[],parts=[],base=body.matrixWorld.clone().invert()
  body.traverse(o=>{if(o.isBone)bones.push(o);else if(o.isMesh&&!o.material.transparent)parts.push(o)})
  const bins=new Map()
  for(let obj of parts){
   let mat=obj.material
   let kind=mat.userData.champion|| (mat===sunPlate?'vael':mat===enamel?'atlas':mat.isMeshBasicMaterial?'rune':mat.color.getHex()===metal?'metal':'fabric')
   if(!bins.has(kind))bins.set(kind,{pos:[],uv:[],normal:[],idx:[],ids:[],weights:[],colors:[]})
   let b=bins.get(kind),start=b.pos.length/3,bone=obj.parent
   while(!bone.isBone)bone=bone.parent
   let id=bones.indexOf(bone),matrix=new T.Matrix4().multiplyMatrices(base,obj.matrixWorld)
   let normalMatrix=new T.Matrix3().getNormalMatrix(matrix)
   let {position,normal,uv}=obj.geometry.attributes,v=new T.Vector3()
   for(let k=0;k<position.count;k++){
    const flex=obj.userData.flex
    let blend=obj.userData.cloth?Math.min(1,Math.max(0,(-position.getY(k)-.12)*1.52)):0
    if(flex){
     blend=.48*Math.max(0,1-Math.abs(position.getY(k)-flex.y)/.092)
    }
    const facial=obj.userData.faceWeights?.[k]
    if(facial)blend=facial[1]
    v.fromBufferAttribute(position,k).applyMatrix4(matrix)
    b.pos.push(v.x,v.y,v.z)
    b.ids.push(id,blend?bones.indexOf(facial?.[0]??flex?.joint??obj.userData.cloth):0,0,0);b.weights.push(1-blend,blend,0,0)
    v.fromBufferAttribute(normal,k).applyNormalMatrix(normalMatrix)
    b.normal.push(v.x,v.y,v.z);b.uv.push(uv?.getX(k)??0,uv?.getY(k)??0)
    const paint=obj.geometry.attributes.color
    if(mat.vertexColors&&paint)b.colors.push(paint.getX(k),paint.getY(k),paint.getZ(k))
    else b.colors.push(mat.color.r,mat.color.g,mat.color.b)
   }
   let idx=obj.geometry.index
   for(let k=0;k<(idx?.count??position.count);k++)b.idx.push(start+(idx?idx.getX(k):k))
   obj.removeFromParent()
  }
  let skeleton=new T.Skeleton(bones)
  for(let [kind,b] of bins){
   let geom=new T.BufferGeometry()
   for(let [name,data,n] of [['position',b.pos,3],['normal',b.normal,3],['uv',b.uv,2],['color',b.colors,3],['skinWeight',b.weights,4]])geom.setAttribute(name,new T.Float32BufferAttribute(data,n))
   geom.setAttribute('skinIndex',new T.Uint16BufferAttribute(b.ids,4));geom.setIndex(b.idx)
   let mat=typeof kind==='number'?championMats[kind]:kind==='vael'?sunPlate:kind==='atlas'?enamel:kind==='rune'?new T.MeshBasicMaterial({vertexColors:true}):new T.MeshStandardMaterial({vertexColors:true,roughness:kind==='metal'?.28:.64,metalness:kind==='metal'?.62:.12,side:T.DoubleSide})
   let sk=new T.SkinnedMesh(geom,mat);body.add(sk);sk.bind(skeleton,body.matrixWorld)
   sk.frustumCulled=false;sk.castShadow=true;sk.receiveShadow=true
  }
 }
 // Profile rows run bottom to top. Radii and offsets allow tapered limbs, fitted plates and curved boots.
 function loft(parent,rows,col,detail=16){
  if(lod)detail=Math.min(detail,lod===1?10:6)
  const geo=new T.BufferGeometry(),pts=[],uv=[],indices=[]
  rows.forEach(([y,rx,rz,z=0,x=0],i)=>{
   for(let k=0;k<=detail;k++){
    let a=k*tau/detail,j=i*(detail+1)+k
    pts.push(x+sin(a)*rx,y,z+cos(a)*rz);uv.push(k/detail,i/(rows.length-1))
    if(i&&k)indices.push(j-detail-2,j-detail-1,j,j-detail-2,j,j-1)
   }
  })
  geo.setAttribute('position',new T.Float32BufferAttribute(pts,3));geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));geo.setIndex(indices);geo.computeVertexNormals()
  return mesh(parent,geo,col,0,0,0)
 }
 function plume(parent,points,r,col){
  let path=new T.CatmullRomCurve3(points.map(p=>new T.Vector3(...p)))
  let segments=[9,5,3][lod],sides=[5,4,3][lod],geometry=new T.TubeGeometry(path,segments,r,sides,false),attr=geometry.attributes.position
  for(let i=0;i<attr.count;i++){
   let u=Math.floor(i/(sides+1))/segments,center=path.getPointAt(u),v=new T.Vector3().fromBufferAttribute(attr,i)
   v.lerp(center,Math.pow(u,2.4)*.98);attr.setXYZ(i,v.x,v.y,v.z)
  }
  return mesh(parent,geometry,col,0,0,0)
 }
 function mantle(parent,h,tint){
  let tip=joint(parent,0,-.38,0)
  let cloth=tint||[ivory,0x9c1d14,0x155262][h],length=[1.24,.87,1.18][h]
  for(let side of [-1,1]){
   let geo=new T.PlaneGeometry(1,1,[10,6,3][lod],[14,8,4][lod]),pos=geo.attributes.position
   for(let j=0;j<pos.count;j++){
    let u=pos.getX(j)+.5,v=.5-pos.getY(j)
    let x=(u-.5)*(.26+.19*v)+side*(.128+.084*v)
    pos.setXYZ(j,x,-v*(length-.21*Math.abs(u-.5)),-.045-.19*v+sin(u*11+side)*(.012+.034*v))
   }
   geo.computeVertexNormals()
   let fabric=mesh(parent,geo,brocade(cloth),0,0,0);fabric.userData.cloth=tip
  }
  return tip
 }
 const arcBytes='/*DAWN_ARC*/'
 function dawnArc(){
  const data=Uint8Array.from(atob(arcBytes),c=>c.charCodeAt(0))
  const view=new DataView(data.buffer),pos=[],colors=[]
  for(let i=0;i<data.length;i+=21){
   for(let j=0;j<18;j+=2)pos.push(view.getInt16(i+j,true)/10000)
   for(let k=0;k<3;k++)colors.push(data[i+18]/255,data[i+19]/255,data[i+20]/255)
  }
  const surface=new T.BufferGeometry()
  surface.setAttribute('position',new T.Float32BufferAttribute(pos,3))
  surface.setAttribute('color',new T.Float32BufferAttribute(colors,3))
  surface.computeVertexNormals()
  return surface
 }
 // Bind a distinct relic to the hand before baking the shared skin tiers.
 function relic(parent,code,ward=false){
  const r=group(parent),light=code===0?sun:tones[code],night=0x17263f
  const gem=(x,y,z,w,h,d,color,turn=0)=>{
   const m=mesh(r,geo('relicFacet',()=>new T.OctahedronGeometry(1)),color,x,y,z,color===light)
   m.scale.set(w,h,d);m.rotation.z=turn
  }
  if(ward){
   // Iven's faceted ward is separate from Vael's painted sun shield.
   for(let s=-2;s<=2;s++){
    const a=Math.abs(s),x=s*.146,z=.055-a*a*.023
    gem(x,0,z,.126,.57-a*.095,.086,0x203e77,-s*.08)
    gem(x,.025,z+.031,.108,.52-a*.095,.068,0x98e5ff,-s*.08)
    gem(x,.03,z+.084,.02,.32-a*.065,.024,light,-s*.08)
   }
   ring(r,0,.03,.145,.176,metal,.016)
   ring(r,0,.03,.15,.151,light,.006)
   gem(0,.03,.154,.126,.22,.04,night)
   gem(0,.03,.181,.09,.15,.039,light)
   for(let i=0;i<8;i++){
    const a=i*tau/8
    gem(.18*sin(a),.03+.18*cos(a),.15,.022,.077,.024,metal,-a)
   }
   return r
  }
  // Standalone art tools can still export the original revision.
  if(code===0&&typeof atob==='function'&&arcBytes.length>100){
   const surface=new T.MeshStandardMaterial({vertexColors:true,metalness:.42,roughness:.32,side:T.DoubleSide})
   mesh(r,geo('dawnArc',dawnArc),surface,0,0,0)
   return r
  }
  const length=[.84,.42,0,.87,.34,.94,.68,.31,1.12][code]
  cyl(r,0,.18,0,.024,.019,length,night,8)
  for(const y of [-.04,.18+length*.44])cyl(r,0,y,0,.034,.034,.05,metal,8)
  const y=.18+length*.5
  if(code===0){
   // Split sun edge with a gold spine and a suspended amber core.
   for(const s of [-1,1]){
    gem(s*.118,y,0,.12,.28,.072,metal,-s*.45)
    gem(s*.139,y+.03,.008,.085,.25,.076,ivory,-s*.45)
    gem(s*.16,y+.07,.021,.037,.19,.065,light,-s*.45)
   }
   ring(r,0,y,.074,.119,metal,.018)
   ring(r,0,y,.08,.09,light,.007)
   gem(0,y,.06,.092,.162,.046,night)
   gem(0,y,.105,.055,.118,.031,light)
   for(const s of [-1,1]){
    gem(s*.148,y+.039,.068,.041,.176,.012,0x1c4274,-s*.45)
    gem(s*.155,y+.054,.083,.013,.123,.008,light,-s*.45)
   }
  }else if(code===1||code===4||code===7){
   const count=code===1?2:code===4?3:5
   for(let i=0;i<count;i++){
    const a=(i-(count-1)/2)*(code===1?.9:.4)
    gem(.23*sin(a),y-.06+.23*cos(a),0,.074,.305,.051,night,-a)
    gem(.25*sin(a),y-.06+.25*cos(a),.016,.041,.29,.048,light,-a)
   }
  }else if(code===3){
   for(const s of [-1,1]){
    gem(s*.16,y,0,.195,.238,.138,0x562c38,s*.28)
    gem(s*.25,y,.018,.076,.215,.11,light,s*.28)
   }
   gem(0,y+.08,0,.117,.225,.154,metal)
  }else{
   const count=code===5?5:code===6?3:8
   ring(r,0,y,0,.151,metal,.017)
   for(let i=0;i<count;i++){
    const a=i*tau/count
    gem(.17*sin(a),y+.17*cos(a),0,.046,i%2?.083:.14,.037,i%2?metal:light,-a)
   }
   gem(0,y,0,.076,.115,.063,light)
  }
  return r
 }
 function makeBody(h,root,code=h,equipped=true){
  const extra=code>=3,job=code%3
  if(extra)h=job===2?2:1
  const paint=(m,k,row)=>extra?championSurface(m,code,row):h===0?sunSurface(m,row===0?0:1):dress(m,k,row)
  const wide=extra?[1.39,.93,1.02,1.36,1.12,.98][code-3]:[1.42,.89,1][h],skin=[0xd4875e,0xcb855e,0x75432b][h],hair=extra?[0x241722,0x47206f,ivory,ivory,coal,0x281843][code-3]:[0xece8fa,0x891a0c,0x4e4442][h],armor=[0xd7dcf6,0x562326,0x294456][h],light=extra?tones[code]:palettes[h]
  let body=group(root),pelvis=joint(body,0,.942,0),torso=joint(pelvis,0,.075,0),hips=[],arms=[]
  let cape=joint(torso,0,.423,-.135),tip=h===0?cloak(cape):mantle(cape,h,extra?[0x812718,0x55249a,0x0b815c,0x355cb8,0xa11b32,0x633691][code-3]:null)
  for(let s of [-1,1]){
   let hip=joint(pelvis,s*.108*wide,-.017,0),knee=joint(hip,0,-.424,0),foot=joint(knee,0,-.408,0)
   hips.push({hip,knee,foot})
   if(!h)dawnLeg(hip,knee,foot,s)
   else{
   loft(hip,[[-.443,.072,.068],[-.36,.077,.08],[-.21,.096,.11,.018],[-.08,.102,.118],[.032,.088,.095]],coal)
   paint(loft(knee,[[-.429,.053,.06],[-.361,.06,.069],[-.175,.077,.095,-.018],[-.09,.095,.11,-.023],[.024,.082,.078]] ,armor),h,2)
   oval(knee,0,.005,.075,.084,.094,.052,metal)
   oval(knee,0,.007,.1,.063,.062,.043,armor)
   mesh(knee,new T.OctahedronGeometry(.071),metal,0,.004,.119).scale.set(.87,1.23,.42)
   for(let y of [-.091,-.319])cyl(knee,0,y,0,y<-.2?.067:.093,y<-.2?.069:.095,.024,metal).scale.z=1.26
   loft(foot,[[-.09,.078,.153,.062],[-.047,.084,.16,.063],[-.011,.079,.118,.029],[.063,.056,.062]],coal)
   oval(foot,0,-.044,.145,.08,.042,.093,h===2?0x23465d:0x242442)
   oval(foot,0,-.073,.073,.089,.021,.16,coal)
   cyl(foot,0,-.029,.128,.071,.079,.014,metal,10).scale.z=1.29
   if(!lod)box(foot,0,.004,.124,.027,.008,.104,metal).rotation.x=.25
   if(extra){
    const plate=paint(loft(hip,[[-.264,.099,.115,.016],[-.178,.109,.12,.01],[-.111,.115,.123]],armor),h,3)
    plate.rotation.z=.047*s
    cyl(hip,0,-.261,.015,.102,.1,.016,metal).scale.z=1.16
    oval(knee,0,.007,.131,.041,.05,.019,metal)
   }
   }
   let shoulder=joint(torso,.243*wide*s,.397,0),elbow=joint(shoulder,0,-.312,0),hand=joint(elbow,0,-.257,0)
   arms.push({shoulder,elbow,hand})
   if(!h)dawnArm(shoulder,elbow,s)
   else{
   loft(shoulder,[[-.337,.057,.063],[-.219,.071,.084],[-.13,.086,.093],[.013,.098,.105]],coal)
   oval(shoulder,0,.006,0,.114*wide,.101,.123,armor)
   for(let j=0;j<3;j++){
    let y=.037-j*.052,b=.117+j*.009
    let plate=loft(shoulder,[[y-.038,b,.128],[y,b*.91,.127],[y+.051,b*.54,.099]],armor)
    plate.rotation.z=s*.25
    if(j!==1)paint(plate,h,extra?3:1)
    cyl(shoulder,s*.012,y-.035,0,b,b+.004,.014,metal).rotation.z=s*.25
   }
   paint(loft(elbow,[[-.27,.052,.052],[-.198,.064,.068],[-.091,.082,.09],[-.04,.081,.085],[.019,.063,.069]],armor),h,1)
   for(let y of [-.06,-.24])cyl(elbow,0,y,0,y<-.15?.064:.089,y<-.15?.063:.09,.018,metal)
   }
   if(!h)dawnGlove(hand,s)
   else{
    oval(hand,0,-.046,0,.056,.072,.045,coal)
    for(let j=-1;j<3;j++)oval(hand,(j-.5)*.025,-.093,.015,.013,.046,.019,armor)
    oval(hand,-s*.042,-.048,.037,.019,.04,.021,skin)
   }
  }
  let chest=paint(loft(torso,[[-.028,.166,.105],[.09,.148,.099],[.176,.159,.113],[.29,.207,.149,.016],[.37,.236,.146,.012],[.423,.209,.114],[.471,.084,.091]],armor,24),h,1)
  chest.scale.x=wide
  if(!h){
   const geo=chest.geometry,p=geo.attributes.position
   for(let i=0;i<p.count;i++){
    const x=Math.abs(p.getX(i)),y=p.getY(i),z=p.getZ(i)
    const pec=Math.exp(-(((x-.106)/.084)**2+((y-.324)/.077)**2))
    const taper=Math.exp(-(((y-.112)/.103)**2))
    p.setXYZ(i,p.getX(i)*(1-.111*taper),y+Math.min(x,.17)*.19,z+Math.max(0,z)*.24*pec)
   }
   geo.computeVertexNormals()
  }
  const belt=loft(pelvis,[[h?-.187:-.123,.223,.156],[-.105,.21,.147],[-.032,.19,.137],[.076,.162,.114]],armor)
  belt.scale.x=h?wide:1.14
  if(h)paint(belt,h,extra?4:2);else belt.material=material(0x152447)
  cyl(pelvis,0,.051,0,.179*wide,.181*wide,.022,metal).scale.z=.69
  if(!h){
   for(let s of [-1,1]){
    for(let n=0;n<2;n++){
     let wing=box(pelvis,s*.124,-.028-.049*n,.128,.249,.035,.036,n?metal:ivory)
     wing.rotation.set(0,s*.21,s*.22)
    }
   }
   mesh(pelvis,new T.OctahedronGeometry(.074),metal,0,-.064,.165).scale.set(1,1.3,.42)
   mesh(pelvis,new T.OctahedronGeometry(.046),0x2456ba,0,-.064,.187).scale.set(.92,1.29,.42)
  }
  oval(torso,0,.307,.166,.025,.035,.016,light,true)
  cyl(torso,0,.476,0,.072,.079,.153,skin)
  let head=joint(torso,0,.602,.017)
  if(!h){
   head.scale.set(1.19,1.13,1.13)
   head.position.y=.617
   sculptVael(head)
  }else{
    let face=loft(head,[[-.125,.034,.05,.038],[-.107,.065,.076,.024],[-.062,.087,.094,.009],[-.015,.103,.105],[.037,.106,.107],[.091,.094,.1],[.126,.062,.073],[.14,.014,.018]],skin,32)
   paint(face,h,0)
  }
  oval(head,0,.034,-.034,.113,.127,.112,hair)
  for(let s of [-1,1])oval(head,s*.097,-.008,0,.019,.034,.016,skin)
  let locks=joint(head,0,.114,-.038)
  if(h===2){
   for(let i=0;i<(extra?7:35);i++){
    let a=i*2.4,b=.24+1.4*i/35
    oval(locks,.094*cos(a)*sin(b),-.062+.082*cos(b),.095*sin(a)*sin(b),.034,.035,.032,extra?hair:i%3?0x635754:0x958a81)
   }
  }else if(h===1)for(let i=-10;i<=10;i+=extra?4:1){
   let s=Math.sign(i)||1,u=i/10,k=Math.abs(u),z=extra?-.285:-.36
   plume(locks,[[u*.037,.016,.041],[s*(.052+.052*k),.004-.034*k,.045-.094*k],[s*(.107+.029*k),-.098+.065*k,-.075],[u*.129,-.204+.04*k,z*.71],[u*.175,-.52+.165*k+.034*cos(i),z-.039*sin(i)]],.026+.013*k,extra?hair:h===1?(i%3?hair:0xd53e0c):(i%3?hair:0xffedcc))
  }
  if(!h){
   crownVael(locks)
   ring(torso,0,.64,-.185,.259,sun,.009)
   ring(torso,0,.64,-.187,.239,metal,.004)
   for(let j=0;j<20;j++){let a=j*pi/10;cyl(torso,.29*cos(a),.64+.29*sin(a),-.185,.0007,.014,j%5?.083:.183,sun,5,true).rotation.z=a-pi/2}
   let shield=joint(arms[0].hand,-.075,-.188,-.048);shield.rotation.x=1.46
   crest(shield).scale.set(.86,.94,1)
   cyl(shield,.075,.045,-.123,.016,.016,.205,coal,10)
   for(let y of [-.047,.137])cyl(shield,.075,y,-.063,.018,.018,.134,metal,10).rotation.x=pi/2
   regalia(torso,hips,head,locks)
  }else if(code===2){
   let staff=joint(arms[0].hand,0,-.048,0);staff.rotation.x=1.16
   cyl(staff,0,.007,0,.02,.016,1.77,metal)
   for(let i=0;i<2;i++)ring(staff,0,.93,0,.132-i*.037,i?mint:metal,.009)
   oval(staff,0,.93,0,.033,.076,.033,mint,true)
  }
  if(equipped&&code!==2){
   const item=relic(arms[1].hand,code)
   item.position.set(.02,-.078,0)
   item.rotation.set(1.49,0,-.31)
  }
  if(code===6){
   const ward=relic(arms[0].hand,code,true)
   ward.position.set(-.085,-.165,0)
   ward.rotation.x=1.35
  }
  if(extra)insignia(code,torso,head,arms,light)
  bakeRig(body)
  return {body,pelvis,torso,hips,arms,cape,tip,locks,head,light}
 }
 function insignia(code,torso,head,arms,light){
  const dark=0x192139
  const crystal=(base,x,y,z,w,h,col)=>{let m=mesh(base,new T.OctahedronGeometry(1),col,x,y,z,col===light);m.scale.set(w,h,w);return m}
  for(const s of [-1,1]){
   if(code===3){
    plume(head,[[s*.068,.049,0],[s*.163,.086,.005],[s*.174,.156,0],[s*.127,.237,-.03]],.052,coal)
    for(let i=0;i<3;i++)crystal(torso,s*(.25+.073*i),.472-i*.02,.014,.071,.13-i*.014,light)
   }
   if(code===4){
    crystal(head,s*.092,.005,-.031,.054,.174,0x552488).rotation.z=-s*.16
    crystal(torso,s*.212,.387,-.13,.061,.182,light).rotation.z=-s*.53
   }
   if(code===5){
    for(let i=0;i<3;i++)crystal(head,s*.132,.064-i*.044,.004,.027,.111-i*.015,i===1?metal:light).rotation.z=-s*(.43+.37*i)
    crystal(torso,s*.21,.45,-.08,.052,.125,0x11735a).rotation.z=-s*.4
   }
   if(code===6){
    for(let i=0;i<3;i++)crystal(head,s*.043*i,.131,0,.036,.101-i*.02,light)
    crystal(torso,s*.317,.418,0,.17,.166,0x3663ae)
    crystal(torso,s*.378,.487,0,.062,.208,light).rotation.z=-s*.5
   }
   if(code===7){
    crystal(torso,s*.274,.406,0,.14,.136,0x96412c)
    cyl(arms[s===1?1:0].elbow,0,-.16,0,.102,.129,.18,dark,8)
    cyl(arms[s===1?1:0].elbow,0,-.189,0,.114,.118,.044,light,8,true)
   }
  }
  if(code===4)crystal(head,0,.108,-.045,.135,.124,0x351848)
  if(code===7)cyl(torso,0,.493,0,.148,.157,.08,0xcd1337,12)
  if(code===8){
   ring(head,0,.055,-.14,.199,light,.007)
   crystal(head,0,.242,-.135,.035,.078,light)
   crystal(head,0,-.035,.115,.03,.086,metal)
  }
 }
