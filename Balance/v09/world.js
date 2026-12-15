const heroes=[
 ['Vael','Tank','Close sweep','Silver Veil',320,3.4,39,.56,3.1,7],
 ['Tala','DPS','Hitscan','Ash Surge',155,4.7,13,.12,24,4],
 ['Sera','Healer','Heal ally / hit rival','Sanctuary',180,3.9,17,.24,22,8]
]
let blocks=[[-13,-10,13,-9],[-13,9,13,10],[-13,-9,-12,9],[12,-9,13,9]]
for(let x of [-6,6])for(let y of [-4,4])blocks.push([x-1,y-1.65,x+1,y+1.65])
for(let y of [-7,7])blocks.push([-1,y-1,1,y+1])
const basalt=blocks
const foundry=basalt.slice(0,4)
for(const sign of [-1,1]){
 for(const y of [-4.1,4.1])foundry.push([sign*4-1.5,y-.8,sign*4+1.5,y+.8])
 foundry.push([-1.2,sign*5.5-1.3,1.2,sign*5.5+1.3])
 for(const y of [-6,6])foundry.push([sign*8-1,y-1,sign*8+1,y+1])
}
function ray(x,y,u,v){
 let d=60
 for(let [a,b,c,e] of blocks){
  let i=(a-x)/(u||1e-9),j=(c-x)/(u||1e-9),k=(b-y)/(v||1e-9),l=(e-y)/(v||1e-9)
  let near=Math.max(Math.min(i,j),Math.min(k,l))
  if(near>=0&&near<=Math.min(Math.max(i,j),Math.max(k,l)))d=Math.min(d,near)
 }
 return d
}
const dist=(p,q)=>Math.hypot(p.x-q.x,p.y-q.y)
function slide(p,x,y){
 function free(u,v){return !blocks.some(([a,b,c,d])=>u>a-.33&&u<c+.33&&v>b-.33&&v<d+.33)}
 if(free(p.x+x,p.y))p.x+=x
 if(free(p.x,p.y+y))p.y+=y
}
function revive(p){
 Object.assign(p,{x:p.team?10:-10,y:[0,-1.6,1.6,-.8,.8,2][p.slot],
 a:p.team?Math.PI:0,hp:heroes[p.h][4],lift:0,vy:0,pitch:0,jumping:false,dead:0,cd:0,active:0,delay:0,flash:0,hit:0})
}
function match(n,forge=false){
 blocks=forge?foundry:basalt
 let w={n,forge,score:[0,0],zone:0,players:[],win:-1,time:0}
 for(let i=0;i<n*2;i++){
  let p={team:i%2,slot:i>>1,h:([0,1,2,1,2,0])[i>>1],kills:0,heal:0,shot:0,contact:0,hurt:0}
  revive(p);w.players.push(p)
 }
 return w
}
function join(w,h){
 let i=w.players.findIndex(p=>!p.human&&p.h===h)
 if(i>=0)w.players[i].human=true
 return i
}
function bot(w,p){
 let allies=p.h===2?w.players.filter(q=>q.team===p.team&&!q.dead&&q!==p&&q.hp<heroes[q.h][4]*.72):[]
 let q=[...allies,...w.players.filter(q=>q.team!==p.team&&!q.dead).sort((a,b)=>dist(a,p)-dist(b,p))]
 .find(q=>{let a=Math.atan2(q.y-p.y,q.x-p.x);return ray(p.x,p.y,Math.cos(a),Math.sin(a))>dist(p,q)})
 let x=(p.team?1:-1)*(p.h===0?.6:1.65),y=[0,-1.2,1.2,-.55,.55,1.6][p.slot]
 if(p.h===0&&q&&dist(p,q)<4&&dist(p,q)>1.45){x=q.x;y=q.y}
 let a=Math.atan2((q||{y}).y-p.y,(q||{x}).x-p.x)+Math.sin(w.time*4+p.slot*3)*.094
 // Return through the central lane after displacement.
 if(Math.abs(p.x)>7&&Math.abs(p.y)>2){x=p.x;y=0}
 let b=Math.atan2(y-p.y,x-p.x)-a,s=Math.hypot(x-p.x,y-p.y)>.42?.68:0
 return {a,pitch:q?Math.atan2(q.lift-p.lift,Math.max(1,dist(q,p))):0,f:s*Math.cos(b),r:s*Math.sin(b),fire:!!q,skill:!!q&&(p.h===1?Math.abs(p.x)>6:p.hp<heroes[p.h][4]*.75)}
}
function step(w,inputs,dt){
 blocks=w.forge?foundry:basalt
 if(w.win>=0)return
 w.time+=dt
 let count=[0,0]
 for(let [i,p] of w.players.entries()){
  if(p.dead){if((p.dead-=dt)<=0)revive(p);continue}
  for(let k of ['cd','active','delay','flash','hit'])p[k]=Math.max(0,p[k]-dt)
  let m=p.human?inputs[i]:bot(w,p)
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
  function heal(q,n){let h=Math.min(n,heroes[q.h][4]-q.hp);q.hp+=h;p.heal+=h}
  if(p.h===2&&p.active)for(let q of w.players)if(!q.dead&&q.team===p.team&&dist(p,q)<4)heal(q,23*dt)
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
   let before=q.hp
   if(q.team===p.team){if(p.h!==2||q.hp>=heroes[q.h][4])continue;heal(q,32)}
   else {
    q.hp-=power*(q.h===0&&q.active?.25:1)
    q.hurt++
    q.from=Math.atan2(-dy,-dx)
    if(q.hp<=0){q.hp=0;q.dead=4;q.active=0;p.kills++}
   }
   p.contact++
   p.target=w.players.indexOf(q);p.beam=along
   p.amount=q.hp-before
   if(!p.h){p.sweepCount++;p.sweepDamage+=before-q.hp}
   p.hit=.12
   if(p.h!==0)break
  }
 }
 for(let p of w.players)if(!p.dead&&Math.hypot(p.x,p.y)<2.6)count[p.team]++
 w.zone=count[0]?(count[1]?3:1):count[1]?2:0
 if(w.zone===1||w.zone===2){
  let t=w.zone-1
  if((w.score[t]+=dt*3)>=100){w.score[t]=100;w.win=t}
 }
}
if(typeof module!=='undefined')module.exports={match,step,join,ray,heroes}
