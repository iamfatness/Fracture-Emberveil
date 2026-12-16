// F04. Vael-specific surface atlas, shield profile and sun mantle.
function sunSurface(m,tile){
 const geometry=m.geometry.clone(),p=geometry.attributes.position,uv=geometry.attributes.uv
 geometry.computeBoundingBox()
 const min=geometry.boundingBox.min,size=geometry.boundingBox.getSize(new T.Vector3())
 for(let i=0;i<p.count;i++){
  let u=(p.getX(i)-min.x)/size.x,v=(p.getY(i)-min.y)/size.y
  if(tile===0){
   v=Math.min(.996,.087+1.24*v)
   let x=u-.5,front=Math.max(0,p.getZ(i)/.105)
   let bridge=Math.exp(-x*x*180-(v-.52)**2*37)*.024
   let brow=Math.exp(-((v-.82)**2)*220)*.009
   p.setZ(i,p.getZ(i)+front*(bridge+brow))
  }
  if(tile===2){u=uv.getX(i);v=uv.getY(i)}
  if(tile===3)v=Math.max(0,Math.min(1,(p.getY(i)-.065)*.78+.5))
  uv.setXY(i,(tile%2+.01+.98*u)*.5,((tile<2?1:0)+.01+.98*v)*.5)
 }
 geometry.computeVertexNormals()
 m.geometry=geometry;m.material=sunPlate
 return m
}
function crest(parent,small=false){
 let size=small?.89:1
 const shield=group(parent)
 shield.scale.setScalar(size)
 const outline=[[0,.55],[.23,.49],[.401,.388],[.39,.04],[.305,-.24],[.158,-.48],[0,-.7],[-.158,-.48],[-.305,-.24],[-.39,.04],[-.401,.388],[-.23,.49]]
 for(let [s,z,col] of [[1,0,metal],[.973,.021,coal],[.945,.036,metal],[.906,.055,coal]]){
  const path=new T.Shape(outline.map(([x,y])=>new T.Vector2(x*s,y*s)))
  let panel=mesh(shield,new T.ExtrudeGeometry(path,{depth:.02,bevelEnabled:lod===0,bevelThickness:.008,bevelSize:.008,bevelSegments:2}),col,0,0,z)
  let pos=panel.geometry.attributes.position
  for(let i=0;i<pos.count;i++)pos.setZ(i,pos.getZ(i)-.55*pos.getX(i)**2)
  panel.geometry.computeVertexNormals()

 }
 // Anchor the painted sun at the boss. A fan follows the shield curvature.
 const face=new T.BufferGeometry(),pos=[0,.065,.087],indices=[]
 outline.forEach(([x,y],i)=>{
  pos.push(x*.905,y*.905,.087-.55*(x*.905)**2)
  indices.push(0,1+(i+1)%outline.length,i+1)
 })
 face.setAttribute('position',new T.Float32BufferAttribute(pos,3))
 face.setAttribute('uv',new T.Float32BufferAttribute(new Float32Array(pos.length/3*2),2))
 face.setIndex(indices)
 sunSurface(mesh(shield,face,ivory,0,0,0),3)
 ring(shield,0,.065,.094,.103,metal,.009)
 mesh(shield,new T.OctahedronGeometry(.082),sun,0,.065,.098).scale.z=.34
 if(!lod)for(let [x,y] of outline)oval(shield,x*.951,y*.951,.065-.49*x*x,.012,.012,.012,metal)
 return shield
}
function cloak(parent){
 const tip=joint(parent,0,-.4,0)
 let g=new T.PlaneGeometry(1,1,[32,14,7][lod],[24,10,5][lod]),p=g.attributes.position
 for(let i=0;i<p.count;i++){
  let u=p.getX(i)+.5,v=.5-p.getY(i)
  // Ease the outer folds behind the left pauldron without shifting the central attachment.
  const x=(u-.5)*(.46+.59*v)+.14+.2*v
  const clearance=.016*Math.min(1,Math.max(0,(x-.05)/.15))
  p.setXYZ(i,x,-v*(1.35-.28*(1-u)**4)-.048*sin(12*u)*v,-.038-clearance-.21*v+.049*cos(u*31)*(.26+v))
 }
 const cloth=sunSurface(mesh(parent,g,ivory,0,0,0),2)
 cloth.userData.cloth=tip
 return tip
}
function regalia(torso,hips,head,locks){
 for(let j=0;j<2;j++){
  let s=j?1:-1
  for(let i=0;i<3;i++){
   plume(torso,[[.035*s,.394,.141],[.18*s,.426+i*.012,.087],[.326*s,.465+i*.009,.04],[s*(.483-.021*i),.495+i*.016,-.06]],.023,i%2?ivory:metal)
  }
 }
 for(let i=0;i<6;i++)plume(torso,[[-.149,.435,.119],[.002,.384-i*.008,.164],[.207,.405-i*.011,.112],[.349,.425-i*.032,.084],[.44,.304-i*.032,-.157]],.024,i%4?0x2449aa:metal)
 oval(torso,-.149,.432,.139,.064,.064,.018,metal)
 ring(torso,-.149,.432,.158,.052,sun,.005)
 for(let i=0;i<20;i++){let a=i*pi/10;box(torso,-.149+.081*sin(a),.432+.081*cos(a),.161,.007,i%2?.038:.083,.006,metal).rotation.z=-a}
}

// Each section gives height, half width, depth, forward offset and lateral offset.
// Shape ridges directly in the surface so each LOD retains the same silhouette.
function forgeShape(parent,rows,color,shape,n=16){
 const obj=loft(parent,rows,color,n),g=obj.geometry,p=g.attributes.position
 const count=p.count/rows.length
 for(let i=0;i<p.count;i++){
  const a=tau*(i%count)/(count-1)
  const [dx,dy,dz]=shape(sin(a),cos(a),Math.floor(i/count))
  p.setXYZ(i,p.getX(i)+dx,p.getY(i)+dy,p.getZ(i)+dz)
 }
 g.computeVertexNormals()
 return obj
}
function dawnLeg(hip,knee,foot,s){
 // Quadriceps roll forward into the patella. Keep the inside of the thigh clear.
 const thigh=loft(hip,[[-.45,.065,.067],[-.385,.083,.087,.008],[-.303,.099,.113,.017,s*.009],[-.21,.12,.126,.019,s*.012],[-.119,.125,.122,0,s*.008],[.032,.115,.117,-.016]],coal)
 thigh.userData.flex={joint:knee,y:-.425}
 const calf=loft(knee,[[-.427,.052,.057],[-.337,.059,.071,-.003],[-.214,.081,.098,-.03,s*.007],[-.135,.09,.106,-.034],[-.066,.077,.083,-.009],[.031,.071,.075]],0x142449)
 calf.userData.flex={joint:hip,y:0}
 // The greave turns with the shin. A dark articulated lining and a
 // floating lap under the thigh keep the patella covered at deep flexion.
 oval(knee,0,0,0,.081,.083,.084,coal)
 forgeShape(hip,[[-.448,.075,.077,.01],[-.412,.09,.098,.012],[-.39,.073,.087,.012]],0x233a73,
  (x,z)=>[0,.012*Math.abs(x),.008*Math.max(0,z)],12)
 const cap=oval(hip,0,-.431,.088,.072,.071,.035,metal)
 cap.rotation.x=.24
 mesh(hip,new T.OctahedronGeometry(.048),ivory,0,-.43,.116).scale.set(.83,1.14,.32)
 const ridge=(x,z)=>[0,.028*Math.abs(x),.024*Math.max(0,z)**6]
 forgeShape(knee,[[-.38,.064,.074],[-.302,.07,.082],[-.168,.091,.107,-.015],[-.074,.096,.103],[-.051,.073,.078]],ivory,ridge)
 forgeShape(knee,[[-.36,.065,.076],[-.334,.069,.081]],metal,ridge)
 const point=(x,z)=>[0,.052*Math.abs(x),.03*Math.max(0,z)**4]
 forgeShape(knee,[[-.132,.083,.109,.007],[-.106,.105,.12,.012],[-.026,.108,.129,.014],[.017,.087,.103],[.021,.025,.03]],metal,point,12)
 forgeShape(knee,[[-.108,.093,.116,.021],[-.041,.106,.129,.025],[.001,.08,.108,.009]],0x183367,point,12)
 mesh(knee,new T.OctahedronGeometry(.041),sun,0,-.03,.181).scale.set(.61,1.29,.29)
 // Broad squared toe, inset instep and separate heel and sole profiles.
 const toe=(x,z)=>[.019*x*Math.max(0,z),0,.029*z*(1-Math.abs(z))]
 forgeShape(foot,[[-.096,.084,.156,.064],[-.069,.095,.166,.064],[-.041,.092,.16,.064]],coal,toe)
 forgeShape(foot,[[-.064,.098,.168,.066],[-.045,.098,.166,.066]],metal,toe)
 forgeShape(foot,[[-.047,.094,.165,.067],[-.008,.092,.151,.06],[.019,.074,.097,.02],[.083,.068,.071],[.088,.044,.045]],ivory,toe)
 for(let i=0;i<2;i++){
  const trim=loft(foot,[[-.012,.093,.039,.128-i*.044],[.008,.087,.034,.128-i*.044]],i?0x233a73:metal,10)
  trim.rotation.x=.125
 }
 for(let i=0;i<2;i++){
  const y=-.274+i*.092
  const edge=(x,z)=>[0,.038*Math.abs(x)+.035*s*x,.015*Math.max(0,z)]
  forgeShape(hip,[[y,.136,.153,.01],[y+.085,.125,.135],[y+.118,.101,.12]],i?0x233a73:0x142554,edge)
  forgeShape(hip,[[y-.012,.137,.155,.01],[y+.006,.139,.155,.011]],metal,edge)
 }
}
function dawnArm(shoulder,elbow,s){
 const upper=loft(shoulder,[[-.343,.058,.068],[-.273,.072,.076],[-.209,.092,.101,.019],[-.162,.102,.114,.018],[-.104,.094,.1],[-.038,.133,.13],[.034,.096,.104]],coal)
 upper.userData.flex={joint:elbow,y:-.312}
 const fore=loft(elbow,[[-.273,.054,.052],[-.176,.059,.064,.004],[-.079,.074,.076,.002],[.022,.067,.071]],0x13213c)
 fore.userData.flex={joint:shoulder,y:0}
 for(let i=0;i<2;i++){
  const y=-.16+i*.082,r=.161+i*.018
  const wing=(x,z,k)=>[s*.021,(.084*s*x+.027*Math.abs(x)-.028*Math.max(0,z))*(k<3?1:k===3?.34:0),0]
  forgeShape(shoulder,[[y,r,.158],[y+.078,r*.96,.143],[y+.126,r*.65,.108],[y+.14,.045,.055],[y+.142,.002,.002]],i?ivory:0x253e78,wing)
  forgeShape(shoulder,[[y-.015,r-.013,.144],[y-.008,r+.006,.166],[y+.013,r+.004,.165]],metal,wing)
 }
 const cuff=(x,z)=>[0,.042*s*x,.012*Math.max(z,0)]
 forgeShape(elbow,[[-.247,.074,.078],[-.174,.09,.095],[-.094,.107,.11],[-.059,.106,.105]],ivory,cuff)
 for(const [y,r] of [[-.246,.081],[-.084,.112]])forgeShape(elbow,[[y,r,r],[y+.021,r+.003,r+.003]],metal,cuff,12)
}

function dawnGlove(hand,s){
 // Palm, four unequal curled fingers, inset knuckle plates and opposed thumb.
 loft(hand,[[-.096,.044,.025,.009],[-.078,.057,.034,.005],[-.037,.055,.037],[-.003,.048,.039],[.016,.042,.035]],coal,10)
 for(let j=0;j<4;j++){
  const x=s*(j-1.5)*.025,len=[.058,.064,.058,.047][j]
  const digit=group(hand,x,-.076+.004*Math.abs(j-1),.008)
  digit.rotation.z=s*(j-1.5)*.055
  digit.rotation.x=s<0?-.83:-.39
  cyl(digit,0,-len*.4,0,.014,.012,len*.8,coal,7)
  oval(digit,0,-len*.79,.007,.012,.019,.013,coal).rotation.x=-.8
  if(!lod){
   const plate=box(digit,0,-.012,-.011,.021,.024,.012,ivory)
   plate.rotation.x=-.2
  }
 }
 const thumb=oval(hand,-s*.049,-.052,.03,.021,.044,.02,coal)
 thumb.rotation.z=-s*.41;thumb.rotation.x=-.58
 oval(hand,0,-.045,-.031,.052,.044,.014,metal)
 oval(hand,0,-.044,-.036,.045,.039,.013,0x233a73)
 mesh(hand,new T.OctahedronGeometry(.017),sun,0,-.045,-.05).scale.set(.7,1.45,.31)
}
