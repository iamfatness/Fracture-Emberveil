function buildCourt(T){
 const renderer=new T.WebGLRenderer({antialias:true}),scene=new T.Scene(),cam=new T.PerspectiveCamera(61,16/9,.035,70)
 renderer.setSize(1280,720,false)
 scene.background=new T.Color(0x875975);scene.fog=new T.FogExp2(0xa37581,.033)
 const stone=0x414665,dark=0x252a47,brass=0xdf9856
 function shape(parent,geo,color,x,y,z,lit=true){
 const mat=lit?new T.MeshStandardMaterial({color,roughness:.71,metalness:.23}):new T.MeshBasicMaterial({color})
 const obj=new T.Mesh(geo,mat);obj.position.set(x,y,z);parent.add(obj);return obj}
 function box(p,x,y,z,w,h,d,col){return shape(p,new T.BoxGeometry(w,h,d),col,x,y,z)}
 function pole(p,x,y,z,a,b,h,col,n=8,lit=true){return shape(p,new T.CylinderGeometry(a,b,h,n),col,x,y,z,lit)}
 function orb(p,x,y,z,r,col){return shape(p,new T.IcosahedronGeometry(r,1),col,x,y,z,false)}
 function ring(p,x,y,z,r,col){let m=shape(p,new T.TorusGeometry(r,.035,6,72),col,x,y,z,false);m.rotation.x=Math.PI/2;return m}
 scene.add(new T.HemisphereLight(0xffe4d7,0x747bc0,2.15))
 let sun=new T.DirectionalLight(0xffd8a4,2.7);sun.position.set(7,12,-5);scene.add(sun)
 box(scene,0,-.17,0,30,.32,22,dark)
 const grid=new T.GridHelper(28,28,0x7d7584,0x565675);scene.add(grid)
 for(let [a,b,e,f] of blocks){
 let x=(a+e)/2,z=(b+f)/2,w=e-a,d=f-b,h=w>4||d>4?3.1:4.3
 box(scene,x,h/2,z,w,h,d,stone)
 for(let i of [.16,h-.22,h])box(scene,x,i,z,w+.12,.1,d+.12,i===h?brass:dark)
 for(let s of [-1,1])for(let t of [-1,1])pole(scene,x+s*(w/2-.06),h/2,z+t*(d/2-.06),.13,.19,h,dark)
 }
 for(let i=0;i<40;i++){
 let a=i*Math.PI/20,x=19*Math.cos(a),z=17*Math.sin(a),h=4.5+3*Math.sin(i*39)**2
 pole(scene,x,h/2,z,1.3,1.65,h,dark);pole(scene,x,h+1.7,z,0,1.38,3.5,stone)
 for(let j=0;j<3;j++)pole(scene,x,h-.34-j*.36,z,1.34,1.34,.09,0xffb46b,8,false)
 }
 for(let s of [-1,1]){
 let eclipse=orb(scene,s*28,10,0,4,0x231934);let halo=ring(scene,s*28,10,0,4.12,0xffdf91);halo.rotation.set(0,Math.PI/2,0)
 for(let i=-3;i<=3;i++){
 let x=i*3.45,z=s*8.87
 pole(scene,x,2.35,z,.33,.48,4.7,dark);pole(scene,x,4.78,z,.55,.55,.25,brass)
 pole(scene,x,5.6,z,0,.45,1.5,dark)
 box(scene,x,2.5,z-s*.4,.64,2.6,.08,s>0?0xac3546:0x1a929d)
 orb(scene,x,2.7,z-s*.48,.22,0xffc275)
 }}
 let border=ring(scene,0,.045,0,2.6,0xffcf72);ring(scene,0,.045,0,2.45,0xffc26f)
 for(let i=0;i<36;i++){let a=i*Math.PI/18;box(scene,2.27*Math.cos(a),.04,2.27*Math.sin(a),.18,.04,.055,brass).rotation.y=-a}
 const units=[]
 function hero(q){
 let r=new T.Group();scene.add(r);let col=q.team?0xff4b42:0x31dbf4,coat=[0xcbaa74,0xbc323b,0x248684][q.h]
 let legs=[-.15,.15].map(x=>box(r,x,.36,0,.22,.72,.25,dark))
 pole(r,0,.99,0,.38,.26,.69,coat);pole(r,0,.79,0,.32,.33,.08,brass)
 pole(r,0,1.51,0,.18,.21,.39,dark);pole(r,0,1.55,0,.21,.21,.058,col,8,false)
 for(let s of [-1,1]){box(r,.1,1.09,s*.4,.28,.51,.21,coat);pole(r,0,1.35,s*.39,.16,.22,.2,brass)}
 if(q.h===0){box(r,.39,1,-.28,.11,1.04,.73,brass);box(r,.46,1,-.28,.04,.9,.59,dark)}
 if(q.h===1)pole(r,-.19,1.54,0,.11,.2,.55,0xff501b)
 if(q.h===2)pole(r,.23,.98,.43,.04,.04,1.86,brass)
 let spell=orb(r,.38,1.13,.43,.115,col),aura=ring(r,0,1.08,0,.79,0xffdc76)
 let health=box(r,0,2,0,1,.065,.04,col);health.material=new T.MeshBasicMaterial({color:col})
 return {r,health,legs,spell,aura}}
 return (w,p,a)=>{
 cam.position.set(p.x,1.42,p.y);cam.lookAt(p.x+Math.cos(a),1.42,p.y+Math.sin(a))
 border.material.color.setHex([0xffcf72,0x53deef,0xff6251,0xffffff][w.zone])
 units.forEach(j=>j.r.visible=false)
 w.players.forEach((q,i)=>{
 let j=units[i]??=hero(q)
 j.r.visible=q!==p&&!q.dead;j.r.position.set(q.x,0,q.y);j.r.rotation.y=-q.a
 j.health.rotation.y=q.a-a+Math.PI/2;j.health.scale.x=Math.max(0,q.hp/heroes[q.h][4]);j.aura.visible=q.active>0;j.spell.scale.setScalar(q.flash?2.6:1)
 j.legs.forEach((l,k)=>l.position.x=Math.sin(w.time*8+i+k*Math.PI)*.135)
 })
 renderer.render(scene,cam);g.drawImage(renderer.domElement,0,0)
 }
}
let court3=null
if(!url.searchParams.has('classic'))import('https://cdn.jsdelivr.net/npm/three@0.171.0/build/three.module.min.js').then(t=>court3=buildCourt(t)).catch(()=>console.warn('Classic renderer active'))
