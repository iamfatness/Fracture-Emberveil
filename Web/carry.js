// Accumulate stride by court distance. Keep sway out of the camera and hit tests.
// Corrections, respawns and movement casts must not advance a walk cycle.
function carryPose(s,p,angle,dt,ground){
 const dx=p.x-s.x,dy=p.y-s.y,d=Math.hypot(dx,dy)
 const snap=s.hero!==p.h||s.dead||p.dead||dt<=0||dt>.075||d>.75
 s.x=p.x;s.y=p.y;s.hero=p.h;s.dead=!!p.dead
 if(snap){
  s.phase=s.stride=s.side=s.air=s.drop=0
  return s
 }
 const smooth=1-Math.exp(-dt*16),speed=Math.min(1,d/(dt*4.2))
 const air=p.lift>ground+.025
 if(!air)s.phase=(s.phase+Math.min(d,dt*8)*2.85)%(4*Math.PI)
 s.stride+=((air?0:speed)-s.stride)*smooth
 const side=d>1e-6?speed*(dy*Math.cos(angle)-dx*Math.sin(angle))/d:0
 s.side+=(side-s.side)*smooth
 s.air+=((air?Math.max(-1,Math.min(1,p.vy/5.35)):0)-s.air)*smooth
 // A short compression after ground contact, followed by a smaller rebound.
 const age=1-Math.max(0,Math.min(1,p.land||0))
 s.drop=age===1?0:Math.sin(age*Math.PI*2)*(1-age)*1.45
 return s
}
if(typeof module!=='undefined')module.exports={carryPose}
