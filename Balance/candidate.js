// Experimental tick order for the offline lab only. Loaded after Web/world.js.
function fairStep(w,inputs,dt){
 blocks=w.forge?foundry:basalt
 if(w.win>=0)return
 w.time+=dt
 let count=[0,0],ready=[],hits=[]
 const commands=w.players.map((p,i)=>p.dead?null:p.human?inputs[i]:bot(w,p))
 function heal(p,q,n){let h=Math.min(n,heroes[q.h][4]-q.hp);q.hp+=h;p.heal+=h}
 for(let [i,p] of w.players.entries()){
  if(p.dead){if((p.dead-=dt)<=0)revive(p);continue}
  for(let k of ['cd','active','delay','flash','hit'])p[k]=Math.max(0,p[k]-dt)
  let m=commands[i]
  if(!m)continue
  let [,,,,max,speed,power,rate,range,cool]=heroes[p.h]
  p.a=m.a
  p.pitch=Math.max(-1.2,Math.min(1.2,m.pitch||0))
  if(m.jump&&!p.jumping&&!p.lift)p.vy=5.35
  p.jumping=!!m.jump
  p.vy-=15*dt
  p.lift=Math.max(0,p.lift+p.vy*dt)
  if(!p.lift)p.vy=0
  let u=Math.cos(p.a),v=Math.sin(p.a),s=dt*speed/Math.max(1,Math.hypot(m.f,m.r))
  slide(p,s*(m.f*u-m.r*v),s*(m.f*v+m.r*u))
  if(m.skill&&!p.cd){
   p.cd=cool;p.active=[2,.24,3][p.h]
   if(p.h===1)for(let j=0;j<18;j++)slide(p,u*.18,v*.18)
  }
  ready.push({p,m,u,v})
 }
 // All movement and defenses resolve before any primary. Select contacts from
 // one snapshot, resolve direct heals first, then damage, allowing trades.
 for(const {p} of ready)if(p.h===2&&p.active)for(const q of w.players){
  if(!q.dead&&q.team===p.team&&dist(p,q)<4)heal(p,q,23*dt)
 }
 for(const {p,m,u,v} of ready){
  const [,,,,,,power,rate,range]=heroes[p.h]
  if(!m.fire||p.delay)continue
  p.delay=rate*(p.human?1:1.45);p.flash=.09;p.shot++
  p.target=-1;p.amount=0
  if(!p.h){p.sweepCount=0;p.sweepDamage=0}
  p.beam=Math.min(range,ray(p.x,p.y,u,v))
  if(p.pitch<0)p.beam=Math.min(p.beam,(1.42+p.lift)/-Math.tan(p.pitch))
  for(let q of w.players.filter(q=>q!==p&&!q.dead).sort((a,b)=>dist(p,a)-dist(p,b))){
   let d=dist(p,q),dx=q.x-p.x,dy=q.y-p.y,along=u*dx+v*dy
   if(d>range||along<=0||Math.abs(v*dx-u*dy)>(p.h===0?d*.78:.45)||ray(p.x,p.y,dx,dy)<1)continue
   let height=1.42+p.lift+along*Math.tan(p.pitch)-q.lift
   if(p.h!==0&&(height<.04||height>1.9))continue
   if(p.h===0&&Math.abs(height-1)>1.46)continue
   if(q.team===p.team&&(p.h!==2||q.hp>=heroes[q.h][4]))continue
   hits.push({p,q,along,healing:q.team===p.team,power})
   if(p.h!==0)break
  }
 }
 for(const {p,q,along,healing,power} of hits.sort((a,b)=>Number(b.healing)-Number(a.healing))){
   if(q.dead)continue
   const before=q.hp
   if(healing)heal(p,q,32)
   else {
    q.hp-=power*(q.h===0&&q.active?.25:1)
    q.hurt++
    q.from=Math.atan2(p.y-q.y,p.x-q.x)
    if(q.hp<=0){q.hp=0;q.dead=4;q.active=0;p.kills++}
   }
   p.contact++
   p.target=w.players.indexOf(q);p.beam=along
   p.amount=q.hp-before
   if(!p.h){p.sweepCount++;p.sweepDamage+=before-q.hp}
   p.hit=.12
 }
 for(let p of w.players)if(!p.dead&&Math.hypot(p.x,p.y)<2.6)count[p.team]++
 w.zone=count[0]?(count[1]?3:1):count[1]?2:0
 if(w.zone===1||w.zone===2){
  let t=w.zone-1
  if((w.score[t]+=dt*3)>=100){w.score[t]=100;w.win=t}
 }
}
