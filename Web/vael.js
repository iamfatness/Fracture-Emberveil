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
  p.setXYZ(i,(u-.5)*(.46+.59*v)+.14+.2*v,-v*(1.35-.28*(1-u)**4)-.048*sin(12*u)*v,-.038-.21*v+.049*cos(u*31)*(.26+v))
 }
 const cloth=sunSurface(mesh(parent,g,ivory,0,0,0),2)
 cloth.userData.cloth=tip
 return tip
}
function regalia(torso,hips,head,locks){
 for(let j=0;j<2;j++){
  let s=j?1:-1
  const {knee,foot}=hips[j]
  oval(knee,0,.018,.109,.07,.098,.044,0x16295a)
  mesh(knee,new T.OctahedronGeometry(.042),metal,0,.018,.148).scale.set(.75,1.4,.42)
  oval(foot,0,-.04,.155,.08,.05,.085,ivory)
  for(let z of [.065,.117,.163])oval(foot,0,-.023,z,.081,.027,.013,metal)
  for(let i=0;i<3;i++){
   let plate=loft(hips[j].hip,[[-.316+i*.076,.12,.136,.02],[-.235+i*.076,.113,.13,.01],[-.202+i*.076,.084,.109]],metal)
   plate.material=material(i===2?ivory:0x263553)
   cyl(hips[j].hip,0,-.301+i*.076,.018,.122,.125,.012,metal).scale.z=1.13
  }
  for(let i=0;i<5;i++){
   plume(torso,[[.035*s,.394,.141],[.18*s,.426+i*.012,.087],[.326*s,.465+i*.009,.04],[s*(.51-.018*i),.535+i*.014,-.06]],.023,i%2?ivory:metal)
  }
  for(let i=0;i<12;i+=3){
   let d=i*.008
   plume(locks,[[.032*s,.008,.063],[.094*s,.003-d*.2,.052-d],[s*(.114+.024*sin(i)),-.135,.039-d],[s*(.159+.015*sin(i)),-.238,-.012-d],[s*(.173-d),-.355-d,-.152-d]],.031,i%2?0xbfc5e6:ivory)
  }
 }
 for(let i=0;i<6;i++)plume(torso,[[-.149,.435,.119],[.002,.384-i*.008,.164],[.207,.405-i*.011,.112],[.349,.425-i*.032,.084],[.44,.304-i*.032,-.157]],.024,i%4?0x2449aa:metal)
 oval(torso,-.149,.432,.139,.064,.064,.018,metal)
 ring(torso,-.149,.432,.158,.052,sun,.005)
 for(let i=0;i<20;i++){let a=i*pi/10;box(torso,-.149+.081*sin(a),.432+.081*cos(a),.161,.007,i%2?.038:.083,.006,metal).rotation.z=-a}
}
