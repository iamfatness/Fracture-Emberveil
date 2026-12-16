// Deterministic 60 Hz sampling of combined runtime poses, isolated from the six review clips.
export function transition(side, pitch) {
 const fps=60, blend=1-Math.exp(-12/fps), frames=[]
 let speed=0, guard=0, phase=0
 for(let i=0;i<=fps*3;i++){
  const clock=i/fps
  const target=clock<.15?0:clock<.55?1.2:clock<2.35?3.4:0
  speed+=(target-speed)*blend
  phase=(phase+speed/fps/(1.36+.95*Math.min(1,Math.max(0,(speed-1.2)/1.15))))%1
  guard+=((clock>=.4&&clock<2.4?1:0)-guard)*blend
  const strike=clock>=2.34?2.34:clock>=1.35?1.35:.4
  const swing=clock<strike?1:Math.min(1,(clock-strike)/.56)
  frames.push({phase,clock,speed,guard,swing,pitch,side:side*Math.min(1,speed),
    forward:Math.sqrt(1-side*side),air:0,jump:0,impact:0,fall:0})
 }
 return frames
}
