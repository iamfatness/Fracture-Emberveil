// CMU Graphics Lab captures converted to the local rig by Forge/tools/retarget.py.
// Root translation and combat timing belong to the simulation.
const captures=/*CAPTURES*/
function sampleTake(name,u){
 const frames=captures[name].samples
 let pos=Math.max(0,Math.min(1,u))*(frames.length-1),i=Math.floor(pos),j=Math.min(frames.length-1,i+1)
 return frames[i].map((x,k)=>(x+(frames[j][k]-x)*(pos-i))*.001)
}
// Local and remote animation use the same normalized timing. No simulation pauses.
function easeWindow(t,start,end){
 const x=Math.min(1,Math.max(0,(t-start)/(end-start)))
 return x*x*(3-2*x)
}
function sweepPose(u){
 const load=Math.sin(Math.PI*Math.min(1,u/.19))**2
 const reach=easeWindow(u,.04,.24)*(1-easeWindow(u,.31,.88))
 const follow=easeWindow(u,.19,.44)*(1-easeWindow(u,.44,1))
 return {load,reach,follow}
}
function performVael(rig,state){
 const {pelvis,torso,head,hips,arms,cape,tip,locks}=rig
 const {clock,phase,speed,forward,side,air,jump,guard,swing,pitch,impact,fall}=state
 if(state.facial!==false)expressVael(head,state)
 const mix=(a,b,f)=>a+(b-a)*f
 let rest=sampleTake('idle',clock/4%1),walk=sampleTake('walk',phase),run=sampleTake('run',phase),leap=air?sampleTake('jump',jump):rest
 const movement=Math.min(1,speed/1.2),jog=Math.max(0,Math.min(1,(speed-1.2)/1.15))
 const v=walk.map((a,i)=>mix(mix(rest[i],mix(a,run[i],jog),movement),leap[i],air))
 const {load,reach,follow}=sweepPose(swing)
 const strike=reach?sampleTake('sweep',Math.min(1,Math.max(0,(swing-.17)*1.5))):rest
 const brace=guard*impact,settle=state.landing||0
 const shift=(.1*guard+.1*settle+.052*load)*(1-air)*(1-movement*.68)
 const breath=.012*Math.sin(clock*Math.PI*.5)*(1-movement)
 let yaw=v[1]*.75+.075*load-.12*reach-.065*follow
 pelvis.rotation.set(-fall*1.4,yaw,.12*fall)
 torso.rotation.set(.065+v[3]*.68+.077*guard+.08*settle+.09*reach+breath-.13*impact+.075*brace-.22*pitch,v[2]-yaw+.24*load-reach*(.29+strike[2]*.5)-.38*follow,v[4]*.43-.11*side+.08*reach-.055*brace)
 head.rotation.set(-.08-.25*v[3]-.7*pitch,-.66*torso.rotation.y,-.4*torso.rotation.z)
 let base=0
 for(let j=0;j<2;j++){
  const s=j?1:-1,k=5+5*j,{hip,knee,foot}=hips[j],{shoulder,elbow,hand}=arms[j]
  let flex=v[k+1]+2*shift,thigh=v[k]-shift
  if(!air&&movement>.02){
   // Preserve bend while steering the sagittal excursion for lateral and backward travel.
   let sweep=thigh+.5*flex
   thigh=sweep*forward-.5*flex
   hip.rotation.z=s*.056+v[k+2]*.38-sweep*side*.75
  }else hip.rotation.z=s*(.122+.075*guard)+v[k+2]*.42
  hip.rotation.x=thigh;knee.rotation.x=flex
  foot.rotation.x=-(thigh+flex)*.78
  base=Math.max(base,.425*Math.cos(thigh)+.408*Math.cos(thigh+flex))
  shoulder.rotation.z=s*(.194+.06*movement+(j?0:.255-.72*guard))
  shoulder.rotation.y=j?.08+.24*load-.46*reach-.24*follow:-.05+.87*guard-.09*brace
  if(j){
   shoulder.rotation.x=mix(-.34+.69*v[k+3]-.46*pitch+.31*load-.19*follow,Math.min(-.41,strike[8]-.21)-.56*pitch,reach)
   elbow.rotation.x=-mix(.58+.57*v[k+4]+.36*load,.69*strike[9],reach)
  }else{
   shoulder.rotation.x=-.19+.14*v[k+3]-1.01*guard+.17*brace+.08*load
   elbow.rotation.x=-1.04+.07*guard-.115*v[k+3]
  }
  hand.rotation.x=j?.21*reach-.18*follow:.06+.36*guard+.06*brace
 }
 // Roll the shield across the chest while keeping the boss aimed down the lane.
 arms[0].hand.rotation.y=-.42*guard
 arms[0].hand.rotation.z=-.52*guard
 pelvis.position.y=mix(.112+base+Math.max(0,v[0])*.58,.916,air)-.014*settle
 cape.rotation.x=.16+movement*.19+.055*Math.sin(clock*Math.PI)+.1*follow+.1*settle
 tip.rotation.x=.09*Math.sin(clock*1.5*Math.PI)+.07*movement
 // Bound combined strafe and sweep twist before the skinned folds compress.
 tip.rotation.z=.18*Math.tanh(-side+.25*Math.sin(2*Math.PI*clock)+1.25*follow)
 locks.rotation.x=.32*movement+v[3]*.24;locks.rotation.z=.082*Math.sin(clock*1.5*Math.PI)*movement-.09*follow
}
