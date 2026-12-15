// Authored against the 512 px portrait quadrant in vael-sun. Landmarks follow
// painted features in texture space, so all three resolutions share the UVs.
function sculptVael(head){
 const controls={}
 function control(name,x,y,z){
  const b=joint(head,x,y,z)
  b.name=name;b.userData.rest=b.position.clone()
  controls[name]=b
 }
 control('jaw',0,-.025,.002)
 for(const s of [-1,1]){
  const side=s<0?'R':'L'
  control('brow_'+side,s*.046,.052,.087)
  control('lid_'+side,s*.044,.036,.089)
  control('lower_'+side,s*.044,.026,.089)
  control('smile_'+side,s*.042,-.048,.093)
 }
 const sections=[[0,.09,.067,.009],[60,.102,.096,0],[125,.107,.104,0],[177,.109,.109,0],[251,.103,.106,0],[310,.099,.099,.003],[366,.095,.093,.008],[397,.089,.087,.01],[438,.064,.079,.021],[466,.041,.062,.036],[487,.019,.031,.041]]
 const rows=lod===2?[0,80,127,180,244,310,366,438,487]:lod===1?[0,60,91,111,128,142,169,207,243,265,304,316,322,348,397,438,466,487]:[0,34,57,78,91,101,109,116,125,134,142,153,168,189,212,230,242,249,258,267,280,296,308,316,321,332,342,355,369,397,424,440,454,466,487]
 const n=[36,20,12][lod],points=[],uv=[],indices=[],weights=[],mouth=[]
 const gaussian=(x,w)=>Math.exp(-(x*x)/(w*w))
 const clamp=x=>Math.min(1,Math.max(0,x))
 for(let i=0;i<rows.length;i++){
  const y=rows[i],j=Math.max(1,sections.findIndex(row=>row[0]>=y))
  const a=sections[j-1],b=sections[j],section=k=>a[k]+(b[k]-a[k])*(y-a[0])/(b[0]-a[0])
  for(let k=0;k<=n;k++){
   const t=(k/n-.5)*pi,s=sin(t),c=cos(t),x=s*section(1),d=Math.abs(x),side=x<0?'R':'L'
   const eye=gaussian(d-.044,.029),nose=gaussian(x,.015)
   const py=(198-y)*.000414
   // Orbital rims, cheek plane, temples, nasal bridge, tip and alar wings.
   let relief=eye*(.011*gaussian(y-84,31)-.012*gaussian(y-127,28))
   relief+=.012*gaussian(d-.059,.026)*gaussian(y-184,39)
   relief-=.009*gaussian(d-.068,.023)*gaussian(y-285,55)
   relief+=nose*(.021*gaussian(y-191,76)+.022*gaussian(y-233,24))
   relief+=.014*gaussian(d-.019,.009)*gaussian(y-245,15)
   relief-=.005*gaussian(x,.018)*gaussian(y-266,10)
   relief+=gaussian(x,.044)*(.011*gaussian(y-308,11)+.01*gaussian(y-331,12)-.004*gaussian(y-355,11))
   relief+=.011*gaussian(y-411,51)*gaussian(x,.042)-.004*gaussian(x,.007)*gaussian(y-406,32)
   const depth=section(3)+section(2)*Math.pow(c,.72)+relief*c
   points.push(x,py,depth)
   const px=267+(x<0?96:100)*x/.044
   uv.push(Math.min(509,Math.max(4,px))/1024,1-(y+2)/1024)
   let bone=head,w=0
   const lid=clamp((d-.016)/.012)*clamp((.074-d)/.012)
   if(y<=91){bone=controls['brow_'+side];w=gaussian(y-77,28)*clamp((.095-d)/.025)*clamp(d/.015)}
   else if(y<=125){bone=controls['lid_'+side];w=lid*clamp((y-91)/18)*clamp((125-y)/16)}
   else if(y<=168){bone=controls['lower_'+side];w=lid*clamp((y-125)/17)*clamp((168-y)/26)}
   else if(y>=321){bone=controls.jaw;w=clamp((y-301)/20)*clamp((.048-d)/.026+(y-321)/77)}
   else if(y>260){bone=controls['smile_'+side];w=gaussian(d-.042,.019)*gaussian(y-317,32)}
   weights.push([bone,w])
   const q=i*(n+1)+k
   if(i&&k){
    const strip=y===321&&Math.abs((x+points[(q-1)*3])/2)<.043
    const bin=strip?mouth:indices
    bin.push(q-n-2,q-1,q,q-n-2,q,q-n-1)
   }
  }
 }
 const g=new T.BufferGeometry()
 g.setAttribute('position',new T.Float32BufferAttribute(points,3))
 g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(indices);g.computeVertexNormals()
 const m=mesh(head,g,sunPlate,0,0,0);m.userData.faceWeights=weights
 if(mouth.length){
  // Two ribbons share the original lip edges, with a narrow upper tooth line.
  for(const enamel of [false,true]){
   const lip=new T.BufferGeometry(),vertices=[],binding=[]
   for(const ix of mouth){
    const [x,y,z]=points.slice(ix*3,ix*3+3),lower=y<-.0495
    const top=lower?ix-(n+1):ix,bottom=top+n+1
    let [bone,weight]=weights[ix]
    let dy=y,dz=z
    if(enamel===lower){
     const f=.23*clamp((.039-Math.abs(x))/.016)
     dy=points[top*3+1]-.00007
     dz=points[top*3+2]-.00025
     bone=controls.jaw;weight=weights[bottom][1]*f
    }
    vertices.push(x,dy,dz);binding.push([bone,weight])
   }
   lip.setAttribute('position',new T.Float32BufferAttribute(vertices,3));lip.computeVertexNormals()
   mesh(head,lip,enamel?0xecd9bd:0x351326,0,0,0).userData.faceWeights=binding
  }
 }
 head.userData.expression=controls
 // Rear skull, temple and jaw volume behind the face shell.
 loft(head,[[-.117,.023,.031,.039],[-.087,.073,.058,.019],[-.048,.095,.067,.002],[.009,.106,.088,-.008],[.075,.098,.085,-.004],[.116,.061,.056]],0xb76242,20)
}
function neutralFace(head){
 for(const b of Object.values(head.userData.expression)){
  b.rotation.set(0,0,0);b.position.copy(b.userData.rest)
 }
}
function expressVael(head,state){
 const f=head.userData.expression
 if(!f)return
 const {clock,swing,guard,impact,fall,speed}=state
 const {reach,load,follow}=sweepPose(swing)
 const t=(clock+(state.faceOffset||0))%4
 const blink=easeWindow(t,1.12,1.19)*(1-easeWindow(t,1.23,1.33))
 const effort=Math.min(1,reach+.49*follow),strain=Math.min(1,guard*.36+impact+load*.38)
 const closed=Math.min(1,blink+impact*.82+fall+guard*.16+reach*.12)
 const breath=(.5-.5*cos(clock*pi))*.005
 f.jaw.rotation.x=(.104*effort+.033*impact+breath*(1+Math.min(1,speed)))
 for(const suffix of ['L','R']){
  const sign=suffix==='L'?1:-1
  const brow=f['brow_'+suffix],lid=f['lid_'+suffix],lower=f['lower_'+suffix],smile=f['smile_'+suffix]
  brow.rotation.z=sign*(.135*strain+.074*reach)
  brow.position.y=brow.userData.rest.y-.003*strain+.0028*sin(clock*pi*.5+sign)*.6
  lid.position.y=lid.userData.rest.y-.0065*closed
  lower.position.y=lower.userData.rest.y+.0064*closed
  smile.position.y=smile.userData.rest.y+.0018*sign*(1-strain)-.004*strain-.002*effort
 }
}

// Flattened sculpted locks. Each cross section has a lit ridge and a deep underside.
function crownVael(locks){
 const profile=[0xfff5dc,0xe6e5f6,0xc4c7e3,0x9a9ebc]
 function lock(path,width,thick,shade,side=false){
  const curve=new T.CatmullRomCurve3(path.map(v=>new T.Vector3(...v)))
  const vs=[],idx=[],n=[9,4,3][lod],radial=[6,4,3][lod]
  let axis=new T.Vector3(side?0:1,0,side?1:0)
  for(let i=0;i<=n;i++){
   const u=i/n,center=curve.getPoint(u),dir=curve.getTangent(u)
   const cross=new T.Vector3().crossVectors(dir,axis).normalize()
   axis.crossVectors(cross,dir).normalize()
   const r=.012+.988*Math.pow(Math.sin(pi*Math.pow(u,.83)),.75)
   for(let j=0;j<radial;j++){
    const angle=j*tau/radial,p=center.clone()
    p.addScaledVector(axis,width*r*cos(angle)).addScaledVector(cross,thick*r*sin(angle))
    vs.push(...p.toArray())
    let a=i*radial+j,b=i*radial+(j+1)%radial
    if(i)idx.push(a-radial,b-radial,a,b-radial,b,a)
   }
  }
  const g=new T.BufferGeometry()
  g.setAttribute('position',new T.Float32BufferAttribute(vs,3));g.setIndex(idx);g.computeVertexNormals()
  mesh(locks,g,profile[shade],0,0,0)
 }
 for(let i=-3;i<=3;i++){
  const u=i/3,d=Math.abs(u)
  lock([[u*.082,-.055-.014*d,.116-.033*d],[u*.092-.008,.001-.035*d,.118-.028*d],[u*.111+.014,.045-.036*d,.061],[u*.114+.042,.058-.061*d,-.035],[u*.126+.041,.021-.099*d,-.125],[u*.142+.044,-.148,-.216]],.044,.037,Math.abs(i)%3)
 }
 for(let s of [-1,1]){
  for(let i=0;i<4;i++){
   const d=i/3
   lock([[s*.064,-.059,.062-d*.056],[s*.104,-.027,.058-d*.088],[s*.127,-.085,.048-d*.112],[s*(.131+.028*d),-.206,.018-d*.118],[s*(.148+.039*d),-.302-d*.03,-.036-d*.109],[s*(.136+.071*d),-.406+d*.055,-.12-d*.076]],.045,.031,Math.min(i,2),true)
  }
  lock([[s*.018,-.024,.083],[s*.087,-.001,.096],[s*.119,-.061,.086],[s*.12,-.164,.053],[s*.158,-.213,.008]],.021,.015,0,true)
 }
}
