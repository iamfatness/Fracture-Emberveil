// CMU Graphics Lab captures converted to the local rig by Forge/tools/retarget.py.
// Root translation and combat timing belong to the simulation.
const captures=/*CAPTURES*/
function sampleTake(name,u){
 const frames=captures[name].samples
 let pos=Math.max(0,Math.min(1,u))*(frames.length-1),i=Math.floor(pos),j=Math.min(frames.length-1,i+1)
 return frames[i].map((x,k)=>(x+(frames[j][k]-x)*(pos-i))*.001)
}
function performVael(rig,state){
 const {pelvis,torso,head,hips,arms,cape,tip,locks}=rig
 const {clock,phase,speed,forward,side,air,jump,guard,swing,pitch,impact,fall}=state
 const mix=(a,b,f)=>a+(b-a)*f
 let rest=sampleTake('idle',clock/4%1),walk=sampleTake('walk',phase),run=sampleTake('run',phase),leap=sampleTake('jump',jump),strike=sampleTake('sweep',swing)
 const movement=Math.min(1,speed/1.2),jog=Math.max(0,Math.min(1,(speed-1.2)/1.15))
 const v=walk.map((a,i)=>mix(mix(rest[i],mix(a,run[i],jog),movement),leap[i],air))
 let reach=swing>0&&swing<1?Math.sin(Math.PI*swing)**.65:0
 let yaw=v[1]*.75
 pelvis.rotation.set(-fall*1.4,yaw,.12*fall)
 torso.rotation.set(.065+v[3]*.68+.1*guard-.11*impact-.22*pitch,v[2]-yaw-reach*(.39+strike[2]*.65),v[4]*.43-.11*side)
 head.rotation.set(-.08-.25*v[3]-.7*pitch,-.66*torso.rotation.y,-.4*torso.rotation.z)
 let base=0
 for(let j=0;j<2;j++){
  const s=j?1:-1,k=5+5*j,{hip,knee,foot}=hips[j],{shoulder,elbow,hand}=arms[j]
  let flex=v[k+1],thigh=v[k]
  if(!air&&movement>.02){
   // Preserve bend while steering the sagittal excursion for lateral and backward travel.
   let sweep=thigh+.5*flex
   thigh=sweep*forward-.5*flex
   hip.rotation.z=s*.056+v[k+2]*.38-sweep*side*.75
  }else hip.rotation.z=s*.082+v[k+2]*.42
  hip.rotation.x=thigh;knee.rotation.x=flex
  foot.rotation.x=-(thigh+flex)*.78
  base=Math.max(base,.425*Math.cos(thigh)+.408*Math.cos(thigh+flex))
  shoulder.rotation.z=s*(.194+.06*movement+(j?0:.255*(1-guard)))
  shoulder.rotation.y=j?.08-.4*reach:-.05+.17*guard
  if(j){
   shoulder.rotation.x=mix(-.24+.75*v[k+3]-.46*pitch,Math.min(-.32,strike[8]-.28)-.56*pitch,reach)
   elbow.rotation.x=-mix(.39+.63*v[k+4],.76*strike[9],reach)
  }else{
   shoulder.rotation.x=-.19+.14*v[k+3]-.47*guard
   elbow.rotation.x=-1.04+.24*guard-.115*v[k+3]
  }
  hand.rotation.x=j?.11*reach:.06
 }
 pelvis.position.y=mix(.112+base+Math.max(0,v[0])*.58,.916,air)-guard*.024
 cape.rotation.x=.19+movement*.53+.07*Math.sin(clock*3.4)
 tip.rotation.x=.14*Math.sin(clock*4.6)+.18*movement;tip.rotation.z=-.25*side+.053*Math.sin(6*clock)
 locks.rotation.x=.32*movement+v[3]*.24;locks.rotation.z=.082*Math.sin(clock*5)*movement
}
