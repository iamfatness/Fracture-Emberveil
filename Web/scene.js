// Dimensions in court units. Horizontal simulation maps to world X,Z.
function buildCourt(T){
 const renderer=new T.WebGLRenderer({antialias:true}),scene=new T.Scene(),cam=new T.PerspectiveCamera(63,16/9,.025,140)
 renderer.setSize(1280,720,false)
 scene.add(cam)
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
 function oval(p,x,y,z,a,b,d,col,lit=false){let m=mesh(p,geo('oval',()=>new T.SphereGeometry(1,12,9)),col,x,y,z,lit);m.scale.set(a,b,d);return m}
 function cyl(p,x,y,z,a,b,h,col,n=10,lit=false){
 let m=mesh(p,geo([a,b,n].join(),()=>new T.CylinderGeometry(a,b,1,n)),col,x,y,z,lit);m.scale.y=h;return m}
 function ring(p,x,y,z,r,col,th=.018){return mesh(p,geo('r'+r+':'+th,()=>new T.TorusGeometry(r,th,5,56)),col,x,y,z,true)}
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
 let a=new T.InstancedMesh(list[0].geometry,list[0].material,list.length)
 list.forEach((m,i)=>{a.setMatrixAt(i,new T.Matrix4().multiplyMatrices(inv,m.matrixWorld));p.remove(m)});p.add(a)}
 }
 const hemi=new T.HemisphereLight(0xffede4,0x8c86bc,1.65),key=new T.DirectionalLight(0xffd3a0,2.55),rim=new T.DirectionalLight(0x8fdaff,2.1)
 key.position.set(5,9,4);rim.position.set(-6,3,-5);scene.add(hemi,key,rim)
 const skyline=new T.TextureLoader().load('SKYLINE')
 skyline.colorSpace=T.SRGBColorSpace;skyline.wrapS=T.MirroredRepeatWrapping
 const skyMat=new T.MeshBasicMaterial({map:skyline,side:T.BackSide,fog:false})
 let horizon=mesh(scene,new T.CylinderGeometry(68,68,59,96,1,true),skyMat,0,14,0)
 skyline.repeat.x=3;skyline.offset.x=-.25
 const tile=texture(512,(ctx,s)=>{
 ctx.fillStyle='#1a1c29';ctx.fillRect(0,0,s,s)
 for(let y=0;y<4;y++)for(let x=0;x<4;x++){
 let u=x*128,v=y*128,l=23+4*sin(x*67+y*38)
 ctx.fillStyle='hsl(222,18%,'+l+'%)';ctx.fillRect(u+1,v+1,126,126)
 ctx.strokeStyle='#a1acb044';ctx.strokeRect(u+2,v+2,123,123)
 ctx.strokeStyle='#15182755';ctx.strokeRect(u+9,v+9,109,109)
 ctx.save();ctx.translate(u+64,v+64);ctx.rotate(pi/4);ctx.strokeRect(-36,-36,72,72);ctx.restore()
 }
 for(let j=0;j<42000;j++){ctx.fillStyle=j%2?'#fff1':'#0002';ctx.fillRect(Math.random()*512,Math.random()*512,Math.random()*5,1)}
 })
 tile.wrapS=tile.wrapT=T.RepeatWrapping;tile.repeat.set(6,4.5);tile.anisotropy=4
 let floor=mesh(scene,new T.PlaneGeometry(24,18),new T.MeshStandardMaterial({map:tile,bumpMap:tile,bumpScale:.2,roughness:.5}),0,0,0);floor.rotation.x=-pi/2
 const levels=[]
 function level(forge){
 let root=group(scene),b=group(root),accent=forge?fire:sun
 const stone=forge?0x322836:slate
 for(let [a,z,c,f] of forge?foundry:basalt){
 let x=(a+c)/2,y=(z+f)/2,w=c-a,d=f-z,edge=w>5||d>5,h=edge?1.35:forge?2.8:3.25
 box(b,x,h/2,y,w,h,d,stone);shade(b,x,y,w*2.35,d*2.35)
 for(let j of [.1,.26,h-.18,h])box(b,x,j,y,w+.07,.085,d+.07,j===h?metal:coal)
 for(let sign of [-1,1]){
 for(let side of [-1,1]){
 let X=x+sign*(w/2-.08),Z=y+side*(d/2-.08)
 cyl(b,X,h*.5,Z,.135,.18,h,coal,8)
 for(let j of [.35,h-.32])cyl(b,X,j,Z,.19,.19,.09,metal,8)
 if(!edge)cyl(b,X,h+.35,Z,.01,.18,.72,metal,6)
 }
 if(edge)continue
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
 let wall=group(root,axis?0:s*12.5,0,axis?s*9.5:0);if(!axis)wall.rotation.y=pi/2
 let count=axis?4:3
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
 for(let j=0;j<48;j++){
 let a=j*tau/48
 box(b,2.32*cos(a),.023,2.32*sin(a),j%4?.13:.37,.02,.042,accent,true).rotation.y=-a
 }
 batch(b);return root}
 const border=ring(scene,0,.042,0,2.6,sun,.038);border.material=border.material.clone();border.rotation.x=pi/2
 for(let r of [1.87,2.17,2.49])ring(scene,0,.034,0,r,metal,.012).rotation.x=pi/2
 const motes=new T.BufferGeometry(),dust=new Float32Array(360*3)
 for(let j=0;j<dust.length;j+=3){dust[j]=Math.random()*24-12;dust[j+1]=Math.random()*7;dust[j+2]=Math.random()*18-9}
 motes.setAttribute('position',new T.BufferAttribute(dust,3))
 scene.add(new T.Points(motes,new T.PointsMaterial({color:0xffbf65,size:.063,map:fade,transparent:true,blending:T.AdditiveBlending,depthWrite:false})))
 const atlas=new T.TextureLoader().load('HEROATLAS')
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
 let x=pos.getX(i)/size.x,y=pos.getY(i)/size.y,z=pos.getZ(i)/size.z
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
 // Local character forward is +Z. Articulate hips, knees, shoulders and elbows separately.
 function figure(h){
 let root=group(scene),torso=group(root,0,.93,0),hips=[],arms=[],fx=group(root)
 let skin=[0xc68760,0xd58a63,0x75432b][h],hair=[ivory,0xb62c14,0x64545a][h],armor=[0xcac6bd,0x522834,0x24576b][h],light=palettes[h]
 shade(root,0,0,2.2,1.4)
 let cape=group(torso,0,.54,-.15)
 cyl(cape,0,-.54,-.15,.21,.42,1.14,[ivory,0x9c1f18,0x12506b][h]).scale.z=.22
 cyl(cape,0,-1.07,-.15,.42,.42,.046,metal).scale.z=.23
 for(let s of [-1,1]){
 let hip=group(root,s*.124,.91,0),knee=group(hip,0,-.425,0)
 hips.push({hip,knee})
 oval(hip,0,-.205,0,.116,.274,.126,coal)
 dress(cyl(knee,0,-.18,0,.113,.073,.37,armor),h,2)
 oval(knee,0,-.012,.085,.105,.124,.067,metal)
 oval(knee,0,-.405,.064,.103,.072,.177,coal)
 for(let y of [-.11,-.3])cyl(knee,0,y,0,.108,.102,.037,metal)
 let shoulder=group(torso,.292*s,.492,0),elbow=group(shoulder,0,-.317,0)
 arms.push({shoulder,elbow})
 oval(shoulder,0,-.146,0,.09,.202,.096,coal)
 for(let j=0;j<3;j++)cyl(shoulder,0,.085-j*.061,0,.078+j*.026,.129+j*.024,.093,j===1?metal:armor)
 dress(cyl(elbow,0,-.138,0,.112,.069,.268,armor),h,1)
 for(let y of [-.05,-.244])cyl(elbow,0,y,0,.105,.093,.04,metal)
 oval(elbow,0,-.32,0,.076,.101,.082,skin)
 }
 dress(cyl(torso,0,.331,0,h===0?.324:.272,.174,.489,armor,20),h,1).scale.z=.76
 dress(cyl(torso,0,-.098,0,.178,h===2?.322:.28,.39,armor,16),h,2).scale.z=.78
 cyl(torso,0,.091,0,.192,.192,.022,metal)
 oval(torso,0,.412,.194,.028,.036,.02,light,true)
  cyl(torso,0,.546,0,.124,.118,.19,skin)
 let head=group(torso,0,.739,.027)
 dress(oval(head,0,0,0,.139,.185,.148,skin),h,0)
 oval(head,0,.058,-.049,.154,.175,.15,hair)
 for(let s of [-1,1])oval(head,s*.128,-.005,0,.026,.043,.023,skin)
  let locks=group(head,0,.134,-.053)
 for(let i=-4;i<=4;i++){
 let m=oval(locks,i*.034,-.083,-.06,.042,h===2?.07:.24,.066,hair)
 m.rotation.x=h===1?1.12:.42;m.rotation.z=i*.079
 if(h===2){m.position.y+=.075-.008*i*i;m.position.z=.088}
 }
 if(h===0){
 let halo=ring(torso,0,.76,-.17,.327,sun,.012)
 for(let j=0;j<18;j++){let a=j*pi/9;box(torso,.36*cos(a),.76+.36*sin(a),-.17,j%3?.07:.159,.009,.017,sun,true).rotation.z=a}
 let shield=group(arms[0].elbow,-.084,-.23,.094);shield.rotation.x=1.3
 for(let [r,z,col] of [[.51,0,metal],[.464,.034,coal],[.365,.07,metal],[.322,.1,armor]]){
 let d=cyl(shield,0,0,z,r,r,.06,col,8);d.rotation.x=pi/2;d.scale.z=1.21;if(col===armor){d.geometry=d.geometry.clone();d.geometry.rotateX(pi/2);d.rotation.x=0;d.scale.set(1,1.21,.06);dress(d,h,1)}}
 box(shield,0,0,.153,.057,.93,.06,metal)
 oval(shield,0,0,.202,.102,.132,.075,sun,true)
 }else if(h===1){
 for(let i=-2;i<=2;i++)oval(locks,.045*i,-.155,-.35,.049,.43,.06,i%2?hair:0xe23d13).rotation.x=1.1
 }else{
 let staff=group(arms[0].elbow,0,-.3,0);staff.rotation.x=1.05
 cyl(staff,0,.02,0,.028,.028,1.85,metal)
 ring(staff,0,1,0,.121,metal);glow(staff,0,1,0,.63,mint)
 }
 for(let side of [-1,1]){
 let tabard=box(cape,.14*side,-.63,-.235,.17,1.09,.024,h===1?0x9f250d:h===2?0x0e4755:ivory)
 tabard.rotation.z=.117*side
 }
 let cast=glow(arms[1].elbow,0,-.377,.02,.41,light)
 let spell=oval(arms[1].elbow,0,-.375,0,.064,.069,.058,light,true)
 let band=ring(fx,0,h===0?1:.08,0,h===2?4:h===0?.92:.67,light,.025)
 if(h!==0)band.rotation.x=pi/2
 if(h===0){let shield=oval(fx,0,1,0,1,1.13,1,sun,true);shield.material=new T.MeshBasicMaterial({color:sun,transparent:true,opacity:.18,depthWrite:false})}
 let wisps=[]
 for(let i=0;i<14;i++)wisps.push(glow(fx,0,0,0,.45,light))
 let bar=group(root,0,2.23,0)
 box(bar,0,0,0,1.1,.068,.01,coal,true)
 let life=box(bar,0,0,.012,1,.034,.012,light,true)
 life.material=life.material.clone()
 let phase=0,move=0,attack=0,oldX,oldZ,prevFlash=0,trail=[]
 if(h===1)for(let i=0;i<10;i++)trail.push(glow(scene,0,0,0,.7,fire))
 batch(torso);batch(locks)
 return (q,p,t,dt)=>{
 root.visible=q!==p&&!q.dead
 let dx=q.x-(oldX??q.x),dz=q.y-(oldZ??q.y)
 oldX=q.x;oldZ=q.y
 let travel=Math.hypot(dx,dz)
 if(trail.length)trail.forEach((m,i)=>{m.visible=!!q.active&&root.visible;if(m.visible)m.position.set(q.x-i*.29*cos(q.a),.55+.38*sin(i*12+t*15),q.y-i*.29*sin(q.a))})
 if(!root.visible)return
 root.position.set(q.x,0,q.y);root.rotation.y=pi/2-q.a
 bar.quaternion.copy(root.quaternion).invert().multiply(cam.quaternion)
 life.material.color.setHex(q.team===p.team?0x50e9ff:0xff5449);life.scale.x=Math.max(.01,q.hp/heroes[h][4]);life.position.x=(life.scale.x-1)/2
 move+=(Math.min(1,travel/(dt*3+.0001))-move)*.33;phase+=travel*3.5
 let stride=sin(phase)*move
 torso.position.y=.93+Math.abs(stride)*.043+.011*sin(t*3)
 torso.rotation.x=.122*move;cape.rotation.x=.27+move*.37+.057*sin(t*4);locks.rotation.z=.09*sin(t*4)*(move+.25)
 if(q.flash>prevFlash)attack=1
 prevFlash=q.flash;attack=Math.max(0,attack-dt*4.3)
 hips.forEach(({hip,knee},j)=>{
 let gait=j?stride:-stride
 hip.rotation.x=gait*.56-.1*move;knee.rotation.x=.065+Math.max(0,(j?1:-1)*cos(phase))*.72*move
 let {shoulder,elbow}=arms[j]
 shoulder.rotation.z=(j?1:-1)*.155;shoulder.rotation.x=(j?-.3-attack*.89:-.18)+gait*.22
 elbow.rotation.x=j?-.89+attack*.48:h===0?-1.17:-.94
 })
 torso.rotation.y=h===0?-.62*attack:.18*attack
 cast.scale.setScalar(.37+attack*.88);spell.scale.setScalar(.055+attack*.09)
 fx.visible=q.active>0
 wisps.forEach((m,i)=>{let a=t*2+i*tau/14,r=h===2?3.84:.85;m.position.set(cos(a)*r,.19+((t+i*.43)%1)*1.4,sin(a)*r)})
 }
 }
 // First-person articulated gauntlet, rendered separately to avoid clipping the walls.
 const hands=new T.Scene(),eye=new T.PerspectiveCamera(60,16/9,.01,5)
 hands.add(hemi.clone(),key.clone(),rim.clone())
 const wrist=group(hands),fingers=[],bands=[]
 let sleeves=palettes.map((_,i)=>dress(cyl(wrist,0,-.226,0,.088,.143,.398,coal,12),i,1))
 for(let i=0;i<6;i++)cyl(wrist,0,-.088-i*.048,0,.088+i*.006,.09+i*.006,i%2?.009:.012,i%2?metal:slate,12)
 oval(wrist,0,.036,0,.082,.101,.045,coal)
 for(let j=0;j<5;j++){
 let thumb=j===0,b=group(wrist,thumb?-.069:(j-2.5)*.038,thumb?.023:.104,0)
 b.rotation.z=thumb?.95:-(j-2.5)*.12
 for(let k=0;k<3;k++){
 let l=k===0?.05:.036
 cyl(b,0,l/2,0,.014,.017,l,coal)
 cyl(b,0,l*.82,0,.016,.017,.009,metal)
 b=group(b,0,l,0);b.rotation.x=-.46
 if(!k)fingers.push(b)
 }}
 let focus=group(hands),energy=glow(focus,0,0,0,.48,sun)
 let core=oval(focus,0,0,0,.03,.03,.03,0xfff2d5,true)
 for(let j=0;j<3;j++){let m=ring(focus,0,0,0,.068+.014*j,sun,.002);m.material=m.material.clone();bands.push(m)}
 let units=[],pulse=0,oldFire=0,lastTime=0
 return (w,p,a)=>{
 let forge=+!!w.forge,t=performance.now()*.001,dt=Math.min(.08,t-lastTime);lastTime=t
 if(!levels[forge])levels[forge]=level(forge)
 levels.forEach((l,i)=>l.visible=i===forge)
 hemi.color.setHex(forge?0xffac7c:0xffede4);rim.color.setHex(forge?0xff6633:0x8fdaff)
 horizon.position.set(p.x,13,p.y);horizon.rotation.y=forge?1.18:0
 skyMat.color.setHex(forge?0xff9066:0xffffff)
 let stride=(keys.KeyW||keys.KeyS||keys.KeyA||keys.KeyD)?sin(t*11):0
 cam.position.set(p.x,1.42+.023*stride,p.y);cam.lookAt(p.x+cos(a),cam.position.y,p.y+sin(a));cam.updateMatrixWorld()
 border.material.color.setHex([sun,0x53deef,0xff6251,0xffffff][w.zone])
 for(let j=1;j<dust.length;j+=3)dust[j]=(dust[j]+dt*(forge?.82:.32))%7
 motes.attributes.position.needsUpdate=true
 // A new match can have fewer participants or a different hero in a slot.
 units.slice(w.players.length).forEach(o=>o.update({dead:1,x:0,y:0},p,t,dt))
 w.players.forEach((q,i)=>{
 let item=units[i]??={h:q.h,update:figure(q.h)}
 item.update(q,p,t,dt)
 })
 if(p.flash>oldFire)pulse=1
 oldFire=p.flash;pulse=Math.max(0,pulse-dt*6)
 let color=palettes[p.h]
 sleeves.forEach((s,i)=>s.visible=i===p.h)
 wrist.position.set(.33-pulse*.073,-.26+.012*stride+.018*sin(t*2),-.48-pulse*.079)
 wrist.rotation.set(-.78-pulse*.44,.28,-.46+pulse*.28)
 fingers.forEach(j=>j.rotation.x=-.51+pulse*.43)
 focus.position.set(.274-pulse*.05,-.099+.014*sin(t*2),-.633)
 energy.material=materialForLight(color);energy.scale.setScalar(.34+pulse*.31)
 core.scale.setScalar(.024+.003*sin(5*t)+.018*pulse)
 bands.forEach((m,i)=>{m.material.color.setHex(color);m.rotation.set(t*(i+1),t+i,0)})
 renderer.autoClear=true;renderer.render(scene,cam);renderer.autoClear=false;renderer.clearDepth();renderer.render(hands,eye)
 g.drawImage(renderer.domElement,0,0)
 if(p.flash||p.active)effects(p,color,t,pulse)
 }
 function materialForLight(color){
 if(!mats.has('glow'+color)){let light=glow(scene,0,0,0,1,color);scene.remove(light)}
 return mats.get('glow'+color)}
 function effects(p,color,t,pulse){
 g.save();g.globalCompositeOperation='lighter';g.lineWidth=3
 g.strokeStyle=g.shadowColor='#'+color.toString(16).padStart(6,'0');g.shadowBlur=14
 if(p.flash){g.globalAlpha=.6;g.beginPath()
 if(!p.h)g.arc(640,130,320,.68,2.44)
 else {g.moveTo(910-pulse*52,452);g.quadraticCurveTo(746,360+sin(t*50)*32,640,360)}
 g.stroke()}
 if(p.active){
 g.globalAlpha=.44
 if(p.h===1)for(let j=0;j<44;j++){
 let a=j*2.4,r=290+((j*81+t*1200)%380);g.beginPath();g.moveTo(640+r*cos(a),360+r*sin(a));g.lineTo(640+1.43*r*cos(a),360+1.43*r*sin(a));g.stroke()
 }else{
 let f=g.createRadialGradient(640,360,265,640,360,665);f.addColorStop(0,'transparent');f.addColorStop(1,g.strokeStyle);g.fillStyle=f;g.fillRect(0,0,1280,720)
 for(let j=0;j<2;j++){g.beginPath();g.ellipse(640,360,575+j*13,331+j*13,0,0,tau);g.stroke()}
 }}
 g.restore()
 }
}
let court3=null
if(!url.searchParams.has('classic'))import('https://cdn.jsdelivr.net/npm/three@0.171.0/build/three.module.min.js').then(t=>court3=buildCourt(t)).catch(e=>console.warn('Classic renderer active',e))
