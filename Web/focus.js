// First-person silhouettes follow the third-person crest, color and movement.
// Build once, animate locally. No particles or hit tests are added to the simulation.
const facets=geo('focus-facet',()=>new T.OctahedronGeometry(1))
function setting(parent,x,y,z,w,h,d,color,lit=false,turn=0){
 const m=mesh(parent,facets,color,x,y,z,lit)
 m.scale.set(w,h,d);m.rotation.z=turn
 return m
}
const devices=heroes.map((_,h)=>{
 const node=group(focus),tone=tones[h],wings=[]
 const cuff=group(wrist)
 if(h>2){
  const trim=[0,0,0,0x572d22,0x442b62,0x154f45,0x2a5079,0x741f35,0x5b274e][h]
  // Faceted backplates use the hero's own enamel and inlay.
  oval(cuff,0,.036,0,.077,.088,.044,trim)
  const edge=h===6?ivory:metal
  for(const side of [-1,1]){
   setting(cuff,.036*side,.032,.033,.042,.068,.02,edge,false,-side*.28)
   setting(cuff,.036*side,.032,.042,.034,.061,.017,trim,false,-side*.28)
  }
  setting(cuff,0,.034,.055,.023,.046,.012,edge)
  setting(cuff,0,.034,.062,.016,.034,.012,tone,true)
  cyl(cuff,0,-.15,0,.097,.128,.225,trim,h===3?7:12)
  for(const y of [-.056,-.218]){
   const r=y===-.056?.104:.127
   cyl(cuff,0,y,0,r,r,.019,h===6?ivory:metal,12)
   cyl(cuff,0,y-.015,0,r,r,.008,tone,12,true)
  }
  for(let j=-1;j<=1;j++){
   const a=j*.62
   setting(cuff,.108*sin(a),-.135,.108*cos(a),.028,.078,.018,metal).rotation.y=a
   setting(cuff,.12*sin(a),-.135,.12*cos(a),.016,.048,.011,tone,true).rotation.y=a
  }
  batch(cuff)
 }
 // Korr's split basalt core opens into glowing fault lines.
 if(h===3){
  for(let j=0;j<6;j++){
   const shard=group(node);wings.push(shard)
   setting(shard,0,.044,0,.027,.041,.029,0x472a24)
   setting(shard,0,.047,.021,.012,.028,.011,0xff8e34,true)
   setting(shard,0,.058,-.012,.018,.042,.015,metal)
  }
 }
 // Kael alternates two narrow purple vanes with successive darts.
 if(h===4){
  for(const side of [-1,1]){
   const wing=group(node);wings.push(wing)
   setting(wing,0,0,0,.029,.105,.017,0x492375)
   setting(wing,0,.015,.012,.015,.095,.008,tone,true)
   setting(wing,0,-.014,.018,.006,.062,.005,ivory,true)
   ring(wing,0,-.04,0,.026,metal,.003).rotation.x=1.1
  }
 }
 // Iven forms a six-sided frost lattice with a bright axial shard.
 if(h===6){
  setting(node,0,0,0,.036,.084,.03,0x1e6dba)
  setting(node,0,0,.018,.016,.071,.019,ivory,true)
  ring(node,0,0,0,.05,0x91d8ff,.002)
  for(let i=0;i<6;i++){
   const a=i*tau/6
   setting(node,-sin(a)*.067,cos(a)*.067,0,.012,.046,.012,tone,true,a)
   for(const side of [-1,1]){
    const b=a+side*.8
    setting(node,-sin(a)*.063-sin(b)*.013,cos(a)*.063+cos(b)*.013,0,.005,.022,.006,ivory,true,b)
   }
  }
  batch(node)
 }
 // Cass opens five forged petals. Their fan angle tracks the cleave.
 if(h===7){
  for(let i=-2;i<=2;i++){
   const petal=group(node);wings.push(petal)
   const len=.078-Math.abs(i)*.009
   setting(petal,0,len,0,.028,len,.013,0x9c1838)
   setting(petal,0,len,.008,.018,len*.89,.008,tone,true)
   setting(petal,0,len,.016,.003,len*.84,.003,sun,true)
  }
  ring(node,0,0,0,.026,metal,.005)
 }
 return {node,wings,cuff}
})
const bloom=group(rod,0,.078),orbit=group(rod,0,.078)
const petals=[]
for(let i=0;i<7;i++){
 const petal=group(bloom);petals.push(petal)
 petal.rotation.z=i*tau/7
 setting(petal,0,.073,0,.034,.079,.018,0x137456)
 setting(petal,0,.087,.014,.016,.057,.009,tones[5],true)
 setting(petal,0,.072,.022,.003,.061,.004,ivory,true)
}
glow(bloom,0,0,.01,.23,tones[5])
setting(bloom,0,0,.024,.032,.048,.03,ivory,true)
ring(orbit,0,0,0,.113,metal,.004)
for(let i=0;i<8;i++){
 const a=i*pi/4
 setting(orbit,0,0,0,.016,i%2?.069:.102,.011,i%2?metal:tones[8],true,a)
 setting(orbit,-.113*sin(a),.113*cos(a),0,.012,.024,.012,ivory,true,a)
}
batch(orbit)
glow(orbit,0,0,0,.27,tones[8])
function animateDevice(p,t,pulse,cycle){
 const h=p.h
 for(let i=0;i<devices.length;i++)devices[i].node.visible=devices[i].cuff.visible=i===h
 const {node,wings}=devices[h]
 for(let i=0;i<bands.length;i++)bands[i].visible=h<3||h===5||(h===8&&i===1)
 if(h===6||h===7)core.scale.multiplyScalar(.53)
 if(h===8||h===5){
  // Opposed thumb and paired fingers open before a healing release.
  fingers[0].rotation.x+=.22
  fingers[3].rotation.x-=.46*(1-pulse)
  fingers[4].rotation.x-=.55*(1-pulse)
 }
 for(const part of halo)part.visible=h===2
 bloom.visible=h===5;orbit.visible=h===8
 const flare=p.wind?1-p.wind*2:p.ult?.75:0
 if(h===3){
  node.rotation.set(sin(t)*.37,.3*sin(t*1.5),t*.6+cycle*tau)
  wings.forEach((m,i)=>{m.rotation.z=i*tau/6;m.scale.setScalar(1+pulse*.45+flare*.4)})
  fingers.forEach((f,i)=>f.rotation.x-=.51*(1-pulse)+.04*i)
 }else if(h===4){
  wings.forEach((m,i)=>{
   const side=i?1:-1,launch=p.shot%2===i?pulse:0
   m.position.set(side*(.051+.025*flare),.01*sin(t*3+i*pi)+launch*.055,-launch*.175)
   m.rotation.set(-.35-launch,.1*side,-side*(.38+.25*launch))
  })
  fingers[2].rotation.x+=.36;fingers[3].rotation.x-=.61;fingers[4].rotation.x-=.62
 }else if(h===5){
  bloom.rotation.z=t*.42+sin(t*2)*.09
  petals.forEach((m,i)=>m.rotation.x=.33+.25*sin(t*2+i*.45)-.73*pulse-.32*flare)
 }else if(h===6){
  node.rotation.set(.18*sin(t),.36*cos(t*.77),sin(t)*.21+sin(cycle*pi)*.82)
  node.scale.setScalar(.87+pulse*.26+flare*.24)
  wrist.rotation.y+=.26*(1-pulse)
 }else if(h===7){
  node.rotation.z=.23-.82*pulse
  wings.forEach((m,i)=>m.rotation.z=(i-2)*(.27+.34*pulse+.11*flare))
  fingers.forEach((f,i)=>f.rotation.x-=.38*(1-pulse))
 }else if(h===8){
  orbit.rotation.z=-t*.5-.23*pulse
  orbit.rotation.y=.27*sin(t*2)
  orbit.scale.setScalar(1+.16*pulse+.19*flare)
 }
}
