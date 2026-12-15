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
   let kind=mat===sunPlate?'vael':mat===enamel?'atlas':mat.isMeshBasicMaterial?'rune':mat.color.getHex()===metal?'metal':'fabric'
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
    v.fromBufferAttribute(position,k).applyMatrix4(matrix)
    b.pos.push(v.x,v.y,v.z)
    b.ids.push(id,blend?bones.indexOf(flex?.joint??obj.userData.cloth):0,0,0);b.weights.push(1-blend,blend,0,0)
    v.fromBufferAttribute(normal,k).applyNormalMatrix(normalMatrix)
    b.normal.push(v.x,v.y,v.z);b.uv.push(uv.getX(k),uv.getY(k))
    b.colors.push(mat.color.r,mat.color.g,mat.color.b)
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
   let mat=kind==='vael'?sunPlate:kind==='atlas'?enamel:kind==='rune'?new T.MeshBasicMaterial({vertexColors:true}):new T.MeshStandardMaterial({vertexColors:true,roughness:kind==='metal'?.28:.64,metalness:kind==='metal'?.62:.12,side:T.DoubleSide})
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
 function mantle(parent,h){
  let tip=joint(parent,0,-.38,0)
  let cloth=[ivory,0x9c1d14,0x155262][h],length=[1.24,.87,1.18][h]
  for(let side of [-1,1]){
   let geo=new T.PlaneGeometry(1,1,[10,6,3][lod],[14,8,4][lod]),pos=geo.attributes.position
   for(let j=0;j<pos.count;j++){
    let u=pos.getX(j)+.5,v=.5-pos.getY(j)
    let x=(u-.5)*(.26+.19*v)+side*(.128+.084*v)
    pos.setXYZ(j,x,-v*(length-.21*Math.abs(u-.5)),-.045-.19*v+sin(u*11+side)*(.012+.034*v))
   }
   geo.computeVertexNormals()
   let fabric=mesh(parent,geo,cloth,0,0,0);fabric.userData.cloth=tip
  }
  return tip
 }
 function makeBody(h,root){
  const paint=(m,k,row)=>h===0?sunSurface(m,row===0?0:1):dress(m,k,row)
  const wide=[1.42,.89,1][h],skin=[0xd4875e,0xcb855e,0x75432b][h],hair=[0xece8fa,0x891a0c,0x4e4442][h],armor=[0xd7dcf6,0x562326,0x294456][h],light=palettes[h]
  let body=group(root),pelvis=joint(body,0,.942,0),torso=joint(pelvis,0,.075,0),hips=[],arms=[]
  let cape=joint(torso,0,.423,-.135),tip=h===0?cloak(cape):mantle(cape,h)
  for(let s of [-1,1]){
   let hip=joint(pelvis,s*.108*wide,-.017,0),knee=joint(hip,0,-.424,0),foot=joint(knee,0,-.408,0)
   hips.push({hip,knee,foot})
   if(!h)dawnLeg(hip,knee,foot,s)
   else{
   loft(hip,[[-.443,.072,.068],[-.36,.077,.08],[-.21,.096,.11,.018],[-.08,.102,.118],[.032,.088,.095]],coal)
   paint(loft(knee,[[-.429,.053,.06],[-.361,.06,.069],[-.175,.077,.095,-.018],[-.09,.095,.11,-.023],[.024,.082,.078]] ,armor),h,2)
   oval(knee,0,.005,.075,.084,.094,.052,metal)
   oval(knee,0,.007,.1,.063,.062,.043,armor)
   for(let y of [-.091,-.319])cyl(knee,0,y,0,y<-.2?.067:.093,y<-.2?.069:.095,.024,metal).scale.z=1.26
   loft(foot,[[-.09,.078,.153,.062],[-.047,.084,.16,.063],[-.011,.079,.118,.029],[.063,.056,.062]],coal)
   oval(foot,0,-.044,.163,.075,.039,.068,armor)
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
    if(j!==1)paint(plate,h,1)
    cyl(shoulder,s*.012,y-.035,0,b,b+.004,.014,metal).rotation.z=s*.25
   }
   paint(loft(elbow,[[-.27,.052,.052],[-.198,.064,.068],[-.091,.082,.09],[-.04,.081,.085],[.019,.063,.069]],armor),h,1)
   for(let y of [-.06,-.24])cyl(elbow,0,y,0,y<-.15?.064:.089,y<-.15?.063:.09,.018,metal)
   }
   oval(hand,0,-.046,0,.056,.072,.045,coal)
   for(let j=-1;j<3;j++)oval(hand,(j-.5)*.025,-.093,.015,.013,.046,.019,armor)
   oval(hand,-s*.042,-.048,.037,.019,.04,.021,skin)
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
  if(h)paint(belt,h,2);else belt.material=material(0x152447)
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
  let face=loft(head,[[-.125,.034,.05,.038],[-.107,.065,.076,.024],[-.062,.087,.094,.009],[-.015,.103,.105],[.037,.106,.107],[.091,.094,.1],[.126,.062,.073],[.14,.014,.018]],skin,32)
  if(!h){
   // A stronger jaw and swept crown keep the face readable under the halo.
   head.scale.set(1.19,1.13,1.13)
   head.position.y=.617
   const p=face.geometry.attributes.position
   for(let k=0;k<p.count;k++)if(p.getY(k)<-.05)p.setX(k,p.getX(k)*1.12)
  }
  paint(face,h,0)
  oval(head,0,.034,-.034,.113,.127,.112,hair)
  for(let s of [-1,1])oval(head,s*.097,-.008,0,.019,.034,.016,skin)
  let locks=joint(head,0,.114,-.038)
  if(h===2){
   for(let i=0;i<35;i++){
    let a=i*2.4,b=.24+1.4*i/35
    oval(locks,.094*cos(a)*sin(b),-.062+.082*cos(b),.095*sin(a)*sin(b),.034,.035,.032,i%3?0x635754:0x958a81)
   }
  }else if(h===1)for(let i=-10;i<=10;i++){
   let s=Math.sign(i)||1,u=i/10,k=Math.abs(u),z=h===1?-.59:-.18
   plume(locks,[[u*.037,.016,.041],[s*(.052+.052*k),.004-.034*k,.045-.094*k],[s*(.107+.029*k),-.098+.065*k,-.075],[u*.136,-.214+.102*k,z*.51],[u*.208,-.431+.231*k,z-.077*sin(i)]],.026+.013*k,h===1?(i%3?hair:0xd53e0c):(i%3?hair:0xffedcc))
  }
  if(!h){
   for(let i=-3;i<=3;i++){
    const u=i/3,v=Math.abs(u)
    plume(locks,[[u*.076,-.018-.041*v,.087],[u*.089+.014,.049-.054*v,.061],[u*.118+.041,.078-.052*v,-.008],[u*.128+.027,.042-.14*v,-.102],[u*.124+.031,-.16,-.19]],.044,i%2?hair:0xfff3d7)
   }
   ring(torso,0,.64,-.185,.259,sun,.009)
   ring(torso,0,.64,-.187,.239,metal,.004)
   for(let j=0;j<20;j++){let a=j*pi/10;cyl(torso,.29*cos(a),.64+.29*sin(a),-.185,.0007,.014,j%5?.083:.183,sun,5,true).rotation.z=a-pi/2}
   let shield=joint(arms[0].hand,-.075,-.188,-.048);shield.rotation.x=1.46
   crest(shield).scale.set(.86,.94,1)
   cyl(shield,.075,.045,-.123,.016,.016,.205,coal,10)
   for(let y of [-.047,.137])cyl(shield,.075,y,-.063,.018,.018,.134,metal,10).rotation.x=pi/2
   regalia(torso,hips,head,locks)
  }else if(h===2){
   let staff=joint(arms[0].hand,0,-.048,0);staff.rotation.x=1.16
   cyl(staff,0,.007,0,.02,.016,1.77,metal)
   for(let i=0;i<2;i++)ring(staff,0,.93,0,.132-i*.037,i?mint:metal,.009)
   oval(staff,0,.93,0,.033,.076,.033,mint,true)
  }
  bakeRig(body)
  return {body,pelvis,torso,hips,arms,cape,tip,locks,head,light}
 }
