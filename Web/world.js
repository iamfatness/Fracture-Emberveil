const heroes=[
 ['Vael','Tank','Close sweep','Silver Veil',320,3.4,39,.56,3.1,7],
 ['Tala','DPS','Hitscan','Ash Surge',155,4.7,13,.12,24,4],
 ['Sera','Healer','Heal / hit','Sanctuary',180,3.9,17,.24,22,8],
 ['Korr','Tank','Arc cleave','Rift Crash',290,4.1,43,.54,3.55,6],
 ['Kael','DPS','Veil darts','Phase Step',165,5.15,23,.20,12,4],
 ['Nyra','Healer','Mend / hit','Life Thread',175,4.55,16,.22,14,6],
 ['Iven','Tank','Frost bolt','Ice Ward',300,3.45,34,.54,19,8],
 ['Cass','DPS','Fan cleave','Forge Heart',215,4.15,35,.36,4.6,6],
 ['Iskar','Healer','Mend / hit','Star Blessing',155,3.85,23,.39,25,8]
]
const advice=[
 'Reduce damage by 75% for 2s. Sweep grouped rivals.',
 'Dash 3.24m forward. Damage drops beyond 8m.',
 'Heal nearby allies for 3s within 4m and line of sight.',
 'Rush 4.5m and slow nearby enemies for 1.2s.',
 'Blink 3.06 m. Take half damage for 0.55s.',
 'Heal the weakest visible ally within 9m for 62 HP, or yourself.',
 'Reduce damage to allies within 3.5m by 35% for 2.5s.',
 'Gain 30% speed and attack rate for 2s. Fan hits two.',
 'Cleanse within 5m and enhance healing for 3s.'
]
const comps=['Dive','Brawl','Poke']
const lineups=[[3,4,5,1,2,0],[0,7,2,4,5,6],[6,1,8,7,2,3]]
const tones=[0xffd76c,0xff7835,0x52f4ff,0xff5224,0xc780ff,0x52ffac,0x62baff,0xff385f,0xff6ae4]
const role=h=>h%3, melee=h=>h===0||h===3||h===7
const pointRadius=(n,forge=false)=>n===3?3.7:n===5?(forge?4.65:6.25):5.2
const courtSize=(forge,n)=>!forge&&n===5?[52.8,35.2]:[36,26]
function boundary(forge,n){
 const [w,d]=courtSize(forge,n),x=w/2,y=d/2
 return [[-x-1,-y-1,x+1,-y],[-x-1,y,x+1,y+1],[-x-1,-y,-x,y],[x,-y,x+1,y]]
}
const walls=boundary(false,3)
const basalt=walls.slice(),foundry=walls.slice()
for(const s of [-1,1]){
 for(const z of [-6,6]){
  basalt.push([s*8.5-1.25,z-2,s*8.5+1.25,z+2])
  foundry.push([s*5.65-1.3,z-.86,s*5.65+1.3,z+.86])
 }
 basalt.push([-1.65,s*10-1.1,1.65,s*10+1.1],[s*4.8-.7,s*8.2-1,s*4.8+.7,s*8.2+1])
 foundry.push([-1.4,s*8.4-1.5,1.4,s*8.4+1.5],[s*12-1,s*6.5-1.2,s*12+1,s*6.5+1.2])
}
// The five-player layout keeps a clear central lane and two covered doglegs.
const basin=boundary(false,5)
for(const side of [-1,1]){
 basin.push([-1.65,side*10.5-1,1.65,side*10.5+1])
 for(const flank of [-1,1]){
  const pier=(x,z,w,d)=>basin.push([side*x-w/2,flank*z-d/2,side*x+w/2,flank*z+d/2])
  // Stagger the outside route so a team can change lanes behind cover.
  pier(17.6,4.9,2,3.6)
  pier(13.8,11.8,2.6,2.4)
  pier(6.8,14,2,3)
  pier(11.55,4.35,1.4,3.2)
  pier(7.35,5.45,1.9,3.9)
  pier(4.75,9.45,1.45,2.1)
  // Break diagonal fire at the rim while leaving both stair approaches open.
  pier(4.35,4.1,1.25,1.65)
 }
}
const courtBlocks=(forge,n)=>forge?foundry:n===5?basin:basalt
let blocks=basalt
// R, cooldown, duration, X, duration, passive and field notes.
const kits=[
 ['Rally',9,2,'Dawn Wall',4,'Steadfast · halved slow penalty','Speed allies within 5 m by 25%','Allies within 5 m take 45% less damage'],
 ['Slipstream',7,1.6,'Solar Flare',4,'Overwatch · 15% faster fire on high ground','Move 45% faster','Full damage at range and 25% faster fire'],
 ['Grace',8,1,'Daybreak',3,'Mercy · 15% more direct healing below 40% HP','Restore 38 HP to allies within 4 m','Clear pressure and restore 30 HP/s within 6 m'],
 ['Tether',8,1.5,'Fault Line',3,'Momentum · 12% faster off point','Slow enemies within 4 m','Expose enemies within 5 m to 20% more damage'],
 ['Fade',8,1.4,'Nightfall',3,'Ghostwalk · 20% faster while jumping','Shed slows and take 40% less damage','Double dart rate and boost speed 20%'],
 ['Wind Song',9,2,'Second Wind',3,'Flight · 15% faster below half HP','Allies within 5 m resist slows and gain 20% speed','Allies within 5 m take 30% less damage and heal 20 HP/s'],
 ['Rime',8,2,'Whiteout',3,'Permafrost · bolts slow for 0.35s','Reduce incoming damage by 30%','Slow enemies within 6 m and weaken their damage 25%'],
 ['Temper',7,2,'Crucible',4,'Bellows · 10% faster under half HP','Recover 30% of fan damage','Fan strikes all targets at full strength'],
 ['Eclipse',9,2,'Constellation',4,'Solitude · 50% more healing away from other healers','Shield allies within 4 m for 20% reduction','Allies within 7 m ignore pressure and gain 20% attack speed']
]
const formats={3:{charge:3.6,wait:2.55,tempo:{6:1.12,8:1.08,0:.96,4:1.12}},5:{charge:3,wait:2.95,tempo:{0:.9,4:1.12,6:.96}},6:{charge:2.6,wait:3.1,tempo:{4:1.14,5:1.10,6:1.08,7:.96}}}
// Stepped overlooks on the side routes. Return the same boxes to the renderer.
function terraces(forge,n){
 const out=[]
 for(const side of [-1,1])for(let i=-4;i<=4;i++){
  const x=forge?-side*8.7:0,z=side*(forge?3.8:n===5?7.65:6.7)
  const h=Math.min(!forge&&n===5?4:3,5-Math.abs(i))*.36
  out.push(forge?[x,z+i*.56,1.6,.56,h]:[x+i*.8,z,.8,1.9,h])
 }
 return out
}
// One shared traversal table for the authority, prediction, sound and gait.
// Jump impulse (m/s), distance per footfall (m), route coaching.
const strides=[
 [5.35,1.25,'Walk the stairs. Block the approach, then Rally to move your team.'],
 [5.35,1.32,'Jump + E to vault a ledge. Save R for the retreat.'],
 [5.35,1.26,'Take the stairs with your tank. Sanctuary needs line of sight.'],
 [5.35,1.52,'Run faster off point. Save Crash for the final 4.5 m.'],
 [6.35,1.55,'High jump directly to the crown. Keep Phase Step for the exit.'],
 [6.1,1.34,'High jump to cover. Wind Song also speeds nearby allies.'],
 [5.35,1.45,'Anchor the stairs. Keep allies within 3.5 m of Ice Ward.'],
 [5.35,1.42,'Use Forge Heart for a 2s sprint or save it for the fight.'],
 [5.35,1.37,'Cross with cover. Star Blessing clears slows, but cannot close gaps.']
]
function landmarks(forge,n){
 if(forge)return [{name:'Bellows',x:8.7,y:-3.8,tone:147,color:0xff7850},{name:'Kiln',x:-8.7,y:3.8,tone:220,color:0xffce60}]
 const y=n===5?7.65:6.7
 return [{name:'Dusk',x:0,y:-y,tone:523,color:0x62deff},{name:'Dawn',x:0,y,tone:392,color:0xffbd54}]
}
function jumpStep(p,m,ground,dt){
 if(m.jump&&!p.jumping&&p.lift<=ground+.001)p.vy=strides[p.h][0]
 p.jumping=!!m.jump
 p.vy-=15*dt
 p.lift+=p.vy*dt
}
const decks=[terraces(false),terraces(true),terraces(false,5)]
function floorAt(forge,x,y,n=blocks===basin?5:0){
 if(forge?Math.abs(Math.abs(x)-8.7)>.81:Math.abs(y)<5.7)return 0
 for(const [u,v,a,b,h] of decks[forge?1:n===5?2:0])if(Math.abs(x-u)<=a/2+1e-8&&Math.abs(y-v)<=b/2+1e-8)return h
 return 0
}
// Basalt 5v5 uses the same cooldowns and action keys as other courts.
const tankControl={
 0:{radius:3.8,description:'Shove enemies ahead 2 m and speed nearby allies'},
 3:{radius:4,description:'Pull one foe ahead and slow enemies within 4 m'},
 6:{radius:4,description:'Slow and weaken foes 20% in 4 m. Take 30% less damage'}
}
function displace(w,q,x,y){
 q.pushX=x;q.pushY=y;q.pushLeft=.24;q.pushedAt=w.time
}
function tankCast(w,ready){
 for(const {p,alt,u,v} of ready){
  if(!alt||(p.h!==0&&p.h!==3))continue
  let target=null,nearest=Infinity
  for(const {p:q} of ready){
   if(q.team===p.team||q.shelter||q.pushLeft>0||Math.abs(q.lift-p.lift)>1.65)continue
   const dx=q.x-p.x,dy=q.y-p.y,d=Math.hypot(dx,dy)
   if(!d||d>tankControl[p.h].radius||dx*u+dy*v<.6*d||!sight(p,q))continue
   if(q.h===0&&(q.active||q.blocking)&&veilFaces(q,-dx,-dy))continue
   if(p.h===0){displace(w,q,2*dx/d,2*dy/d);p.controlAt=w.time}
   else if(d>2&&(d<nearest||d===nearest&&q.uid<target.uid)){nearest=d;target=q}
  }
  if(target){
   const k=Math.min(1.6,nearest-2)/nearest
   displace(w,target,(p.x-target.x)*k,(p.y-target.y)*k)
   target.pulledAt=p.controlAt=w.time
  }
 }
}
function fields(ready,dt,heal,slice){
 for(const {p} of ready){p.guard=1;p.haste=1;p.boost=1;p.exposed=1;p.weak=1;p.clean=false}
 for(const {p,alt} of ready){
  if(!p.secondary&&!p.ult)continue
  for(const {p:q} of ready){
   const d=dist(p,q)
   if(d>7||!sight(p,q))continue
   if(q.team!==p.team){
    if(p.h===3&&p.secondary&&d<=4)q.slow=Math.max(q.slow,.2)
    if(p.h===3&&p.ult&&d<=5)q.exposed=1.2
    if(slice&&p.h===6&&p.secondary&&d<=tankControl[6].radius&&!q.shelter){
     q.slow=Math.max(q.slow,.2);q.weak=Math.min(q.weak,.8)
    }
    if(p.h===6&&p.ult&&d<=6){q.slow=Math.max(q.slow,.2);q.weak=.75}
    continue
   }
   if(p.secondary){
    if(!p.h&&d<=5)q.boost=Math.max(q.boost,1.25)
    if(p.h===1&&p===q)q.boost=1.45
    if(p.h===4&&p===q){q.guard=Math.min(q.guard,.6);q.clean=true}
    if(p.h===5&&d<=5){q.clean=true;q.boost=Math.max(q.boost,1.2)}
    if(p.h===6&&p===q)q.guard=Math.min(q.guard,.7)
    if(p.h===8&&d<=4)q.guard=Math.min(q.guard,.8)
   }
   if(!p.ult)continue
   if(!p.h&&d<=5)q.guard=Math.min(q.guard,.55)
   if(p.h===1&&p===q)q.haste=1.25
   if(p.h===4&&p===q){q.haste=2;q.boost=Math.max(q.boost,1.2)}
   if(p.h===5&&d<=5)q.guard=Math.min(q.guard,.7)
   if(p.h===8){q.pressure=0;q.haste=Math.max(q.haste,1.2)}
   if(p.h===2&&d<=6)q.pressure=0
  }
 }
 for(const {p} of ready)if(p.clean)p.slow=0
 for(const {p,alt} of ready)if((p.h===2&&(alt||p.ult))||(p.h===5&&p.ult)){
  for(const {p:q} of ready)if(p.team===q.team&&sight(p,q)){
   const d=dist(p,q)
   if(p.h===2&&alt&&d<=4)heal(p,q,38)
   if(p.ult&&d<=(p.h===2?6:5))heal(p,q,dt*(p.h===2?30:20))
  }
 }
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
function slide(p,x,y,clearance=.4){
 function free(u,v){return floorAt(blocks===foundry,u,v)<=Math.max(0,p.lift)+clearance&&!blocks.some(([a,b,c,d])=>u>a-.33&&u<c+.33&&v>b-.33&&v<d+.33)}
 if(free(p.x+x,p.y))p.x+=x
 if(free(p.x,p.y+y))p.y+=y
}
function clearCounter(p){
 delete p.counterUntil;delete p.counterSpent;delete p.pushedAt;delete p.pulledAt;delete p.controlAt;delete p.counterAt
 delete p.pushX;delete p.pushY;delete p.pushLeft
}
const blockSeconds=4
function resetBlock(p){
 delete p.exhausted;delete p.blocking;delete p.blockLeft;delete p.blockWait;delete p.blockHit
}
function updateBlock(p,m,dt){
 p.blockLeft??=blockSeconds
 p.blockWait=Math.max(0,(p.blockWait||0)-dt)
 if(p.blockLeft>=1)p.exhausted=false
 p.blocking=!!m.block&&!p.exhausted&&p.blockLeft>0
 if(p.blocking){
  p.blockLeft=Math.max(0,p.blockLeft-dt-1e-12)
  if(!p.blockLeft)p.exhausted=true
  p.blockWait=p.blockLeft?1:1.6
 }else if(!p.blockWait)p.blockLeft=Math.min(blockSeconds,p.blockLeft+dt*.8)
}
function revive(p){
 resetBlock(p)
 clearCounter(p)
 Object.assign(p,{recap:null,vx:0,vz:0,wind:0,land:0,x:p.team?p.home:-p.home,y:(p.team?-1:1)*[0,-2.85,2.85,-1.48,1.48,4.25][p.slot],
 a:p.team?Math.PI:0,hp:heroes[p.h][4],lift:0,vy:0,pitch:0,jumping:false,slow:0,pressure:0,secondary:0,altCd:0,ult:0,boost:1,guard:1,exposed:1,weak:1,clean:false,dead:0,cd:0,active:0,delay:0,flash:0,hit:0})
}
// Openings keep their direct lane. Wave returns stage behind the home piers.
function stageReturn(p,offset=3.65,home=13.1){
 const sign=p.team?-1:1
 p.y=sign*[offset+1.45,-offset,offset,-offset,offset][p.slot]
 p.x=-sign*(p.slot<3?home:home+1.45)
 p.pier=true
 p.a=exitAngle(p)
}
function exitAngle(p){
 // Approach the inside corner diagonally. Sliding along the pier maintains
 // forward input without rotating the player's camera after spawning.
 return Math.atan2(-Math.sign(p.y)*(p.slot<3 ? .5 : .4),p.team?-1:1)
}
function match(n,forge=false,plans=null){
 blocks=courtBlocks(forge,n)
 const w={contestedTicks:0,tiedTicks:0,count:[0,0],n,radius:pointRadius(n,forge),forge,plans,score:[0,0],zone:0,players:[],win:-1,time:0,bolts:[],tick:0}
 for(let i=0;i<n*2;i++){
  let team=i%2,slot=i>>1
  let p={home:forge?15.2:14.4,uid:i,team,slot,h:(plans?lineups[plans[team]]:[0,1,2,1,2,0])[slot],charge:0,alts:0,ults:0,kills:0,heal:0,shot:0,contact:0,hurt:0}
  revive(p)
  // Only the opening uses the deep gates. Later waves keep the forward piers.
  if(!forge&&n===5){
   const side=team?-1:1
   p.x=-side*(slot>=3?24:22.4)
   p.y=side*[0,-8.3,8.3,1.95,-1.95][slot]
  }
  w.players.push(p)
 }
 return w
}
function join(w,h,team=-1){
 if(!heroes[h])return -1
 const sides=team===-1?[0,1].sort((a,b)=>w.players.filter(p=>p.team===a&&p.human).length-w.players.filter(p=>p.team===b&&p.human).length):[team]
 for(const t of sides){
  const same=w.players.filter(p=>p.team===t&&p.h===h)
  let p=same.find(p=>!p.human)
  if(!p&&!same.length&&w.plans)p=w.players.find(q=>q.team===t&&!q.human&&role(q.h)===role(h))
  if(!p)continue
  if(p.h!==h){
   resetBlock(p)
   const ratio=p.hp/heroes[p.h][4]
   p.wind=0;p.charge=0;p.secondary=0;p.ult=0;p.boost=1;p.h=h;p.hp=ratio*heroes[h][4];p.active=0;p.flash=0;p.hit=0
  }
  p.human=true
  // A fresh connection owns only its own contributions. Keep this out of
  // shared snapshots, including the compact codec's extra player fields.
  Object.defineProperty(p,'run',{configurable:true,value:{
   alive:0,point:0,contested:0,pivotal:0,ability:0,healing:0,goal:0,kills:0,bursts:0,climbs:0,travel:0
  }})
  return w.players.indexOf(p)
 }
 return -1
}
const veilHalfAngle=70*Math.PI/180
function veilFaces(q,x,y){
 const d=Math.hypot(x,y)
 return d>0&&x*Math.cos(q.a)+y*Math.sin(q.a)>=d*(Math.cos(veilHalfAngle)-1e-12)
}
function sight(a,b){return ray(a.x,a.y,b.x-a.x,b.y-a.y)>=1}
// Intersect the incoming path with the guard plane in Vael's facing frame.
function guardBetween(g,q,h){
 if(g===q||g.team!==q.team||!sight(g,q))return false
 const u=Math.cos(g.a),v=Math.sin(g.a),x=q.x-g.x,y=q.y-g.y
 const ax=x*u+y*v,ay=y*u-x*v,az=q.lift-g.lift
 if(ax>-.45||Math.abs(ay)>1.05||Math.hypot(x,y)>2.2||Math.abs(az)>.9)return false
 // Reconstruct the projectile's source from travel, never the caster's current position.
 const dx=h.backX===undefined?h.dx:h.dx*h.travel,dy=h.backY===undefined?h.dy:h.dy*h.travel
 const sx=ax+dx*u+dy*v,sy=ay+dy*u-dx*v
 if(!veilFaces({a:0},sx,sy)||!sight(g,{x:q.x+dx,y:q.y+dy}))return false
 const t=sx/(sx-ax)
 const sz=(h.originLift??h.p.lift)-g.lift
 return Math.abs(sy+(ay-sy)*t)<=.85&&Math.abs(sz+(az-sz)*t)<=.9
}
function walkBurst(p,u,v,n,vault=false){
 // A vault clears only stepped terrain. Solid collision stays active at every substep.
 for(let j=0;j<n;j++)slide(p,u*.18,v*.18,vault?1.45:.4)
}
function bot(w,p){
 let allies=role(p.h)===2?w.players.filter(q=>q.team===p.team&&!q.dead&&q!==p&&q.hp<heroes[q.h][4]*.72):[]
 let q=[...allies,...w.players.filter(q=>q.team!==p.team&&!q.dead).sort((a,b)=>dist(a,p)-dist(b,p))]
 .find(q=>{let a=Math.atan2(q.y-p.y,q.x-p.x);return ray(p.x,p.y,Math.cos(a),Math.sin(a))>dist(p,q)})
 let x=(p.team?1:-1)*(melee(p.h)?.6:1.65),y=[0,-1.2,1.2,-.55,.55,1.6][p.slot]
 if(melee(p.h)&&q&&dist(p,q)<4&&dist(p,q)>1.45){x=q.x;y=q.y}
 let a=Math.atan2((q||{y}).y-p.y,(q||{x}).x-p.x)+Math.sin(w.time*4+p.slot*3)*.094
 // Return through the central lane after displacement.
 if(Math.abs(p.x)>7&&Math.abs(p.y)>2){x=p.x;y=0}
 let b=Math.atan2(y-p.y,x-p.x)-a,s=Math.hypot(x-p.x,y-p.y)>.42?.68:0
 return {a,pitch:q?Math.atan2(q.lift-p.lift,Math.max(1,dist(q,p))):0,f:s*Math.cos(b),r:s*Math.sin(b),fire:!!q,skill:!!q&&(p.h===1?Math.abs(p.x)>6:p.hp<heroes[p.h][4]*.75)}
}
// Test controllers use only normal player commands at 10Hz. No changes to hero stats.
// The same noise sequence follows each role slot when sides swap.
const tactics=['Dive','Brawl','Poke']
// Dive aims to keep a target in front after Rift Crash. Poke saves its
// single frontline commitment for crossing onto the objective.
function crashWindow(w,p,a,style,ray){
 if(w.n!==5||w.forge||style===1)return true
 const u=Math.cos(a),v=Math.sin(a),x=p.x+4.5*u,y=p.y+4.5*v
 if(style===2&&(Math.hypot(p.x,p.y)<=w.radius||Math.hypot(x,y)>w.radius||ray(p.x,p.y,u,v)<=4.5))return false
 return w.players.some(q=>q.team!==p.team&&!q.dead&&Math.hypot(q.x-x,q.y-y)<3&&(q.x-x)*u+(q.y-y)*v>1)
}
// Use only players this observer can see. A hidden teammate can still rescue
// the apparent straggler. These priorities never change damage or healing.
function opening(w,p,q,style,d,ray){
 if(w.n!==5||w.forge||q.shelter||d>heroes[p.h][8]+(style===0?4.5:0))return 0
 const isolated=!w.players.some(a=>a!==q&&a.team===q.team&&!a.dead&&
  Math.hypot(a.x-q.x,a.y-q.y)<=5&&ray(p.x,p.y,a.x-p.x,a.y-p.y)>=1&&
  ray(q.x,q.y,a.x-q.x,a.y-q.y)>=1)
 if(!isolated)return 0
 // Dive commits to a separated backliner. Brawl holds the close pocket.
 // Poke can switch lanes to pressure someone crossing without support.
 if(style===0)return role(q.h)===2?3.5:2
 if(style===1)return d<=4.6?1.4:0
 return role(p.h)===1?3:1.5
}
// Against a visible Iven, let Vael lead the initial crossing. Preserve aim,
// lateral movement and retreat. A hidden enemy cannot trigger this response.
function stageKael(w,p,cmd,ray){
 if(w.n!==5||w.forge||p.h!==4||w.tick>=360)return
 const tank=w.players.find(q=>q.team===p.team&&q.h===0)
 if(!tank||!w.players.some(q=>q.team!==p.team&&q.h===6&&!q.dead&&
  ray(p.x,p.y,q.x-p.x,q.y-p.y)>=1))return
 const sign=p.team?-1:1,lead=(p.x-tank.x)*sign
 const c=Math.cos(cmd.a),s=Math.sin(cmd.a)
 if((lead> -2||tank.dead)&&c*sign>0)cmd.skill=false
 if(tank.dead||lead<=-.75)return
 const dx=cmd.f*c-cmd.r*s
 if(dx*sign>0){cmd.f-=dx*c;cmd.r+=dx*s}
}
// Cass follows Vael's shoulder on the first approach. Preserve targeting
// and firing decisions. Human inputs always override these bot orders.
function escortOpening(w,orders,team,ray){
 if(w.n!==5||w.forge||w.time>5)return
 const i=w.players.findIndex(p=>p.team===team&&p.h===0&&!p.dead)
 const j=w.players.findIndex(p=>p.team===team&&p.h===7&&!p.dead)
 if(i<0||j<0)return
 const tank=w.players[i],cass=w.players[j],sign=team?-1:1
 const lead=sign*tank.x,dx=cass.x-tank.x,dy=cass.y-tank.y
 const u=Math.cos(tank.a),v=Math.sin(tank.a)
 if(lead> -1.5||u*sign<.5||Math.hypot(dx,dy)>4.5||ray(tank.x,tank.y,dx,dy)<1)return
 const cmd=orders[j]
 const x=-dx-u*1.35+v*.7,y=-dy-v*1.35-u*.7
 if(ray(cass.x,cass.y,x,y)>=1){
  const delta=Math.atan2(y,x)-cmd.a,pace=Math.min(.88,Math.hypot(x,y)*1.8)
  cmd.f=pace*Math.cos(delta);cmd.r=pace*Math.sin(delta)
 }
 if(tank.counterUntil>w.time||lead< -10||Math.hypot(dx,dy)>=2.5)return
 let trigger=0
 for(const q of w.players){
  const x=q.x-tank.x,y=q.y-tank.y
  if(q.dead||q.team===team||!veilFaces(tank,x,y)||ray(tank.x,tank.y,x,y)<1)continue
  // Save the end of Veil for the exposed rim against Iven. A visible
  // Korr can close much earlier. Otherwise keep the regular close guard.
  if(q.h===3)trigger=10
  if(q.h===6)trigger=Math.max(trigger,7)
 }
 if(lead>=-trigger)orders[i].skill=true
}
function decide(w,plans,seed,tick,ray,heroes,spread=1,crash=crashWindow,crossing=stageKael,escort=escortOpening){
 const orders=[]
 for(const [i,p] of w.players.entries()){
  if(p.dead){orders.push(null);continue}
  const style=plans[p.team],sign=p.team?-1:1
  const lane=sign*[0,-1,1,1,-1,-1][p.slot],slot=p.slot
  let target=null,best=Infinity,ally=null,low=.73
  for(const q of w.players){
   if(q===p||q.dead)continue
   const dx=q.x-p.x,dy=q.y-p.y,d=Math.hypot(dx,dy)
   if(ray(p.x,p.y,dx,dy)<1)continue
   const hp=q.hp/heroes[q.h][4]
   if(q.team===p.team){
    if(p.h%3===2&&hp<low){low=hp;ally=q}
   }else{
    const cost=d+hp*1.2-(style===0&&q.h%3===2?2:0)+(style===2&&q.active&&q.h%3===0&&(q.h!==0||w.n!==5||w.forge||veilFaces(q,-dx,-dy))?4:0)-opening(w,p,q,style,d,ray)
    if(cost<best||cost===best&&q.uid<target.uid){target=q;best=cost}
   }
  }
  const d=target?Math.hypot(target.x-p.x,target.y-p.y):99
  const phase=seed*2.39996+slot*1.71,t=tick*.1
  const wave=sign*Math.sin(t*3+phase),control=w.zone===1+p.team
  let x,y
  const drift=Math.sin(seed*1.753+Math.floor(t/5)*2.18+slot*4.7+style*1.62+t*.6)
  // Keep distinct pockets around the rim, choosing a side lane by roster slot.
  const flank=sign*[0,-1,1,1,-1,1][p.slot]
  const rr=w.radius
  if(melee(p.h)){
   const reach=p.h===7?3.45:2.32
   x=-sign*(p.h===7?rr*.6:rr*.33);y=flank*rr*.62
   if(target&&d<9&&Math.hypot(target.x,target.y)<rr+2.25){
    const gap=Math.max(1,d)
    x=target.x+(p.x-target.x)*reach/gap
    y=target.y+(p.y-target.y)*reach/gap+flank*.55
    if(d<reach-.2){x=p.x;y=p.y}
   }
  }else if(p.h===6){x=-sign*(rr-.75);y=wave*.75}
  else if(p.h===4){x=target?target.x-sign*(w.n===3?3.25:1.85):sign*.9;y=flank*(rr-.55)+.4*wave}
  else{
   // Basalt Poke supports should contest from the inner rim. The DPS keeps its extra setback.
   const setback=w.n===5&&!w.forge?(w.pokeOffset??-.85):1.5
   const behind=style===2?(w.n===6?-.92:setback):style===0?-1.6:-.85
   x=-sign*(rr+behind+(role(p.h)===1?1.15:0)+drift)
   y=flank*(rr*.55+.6*wave)
  }
  const need=w.zone===2-p.team||!w.players.some(q=>q.team===p.team&&!q.dead&&role(q.h)===0)
  if(need&&(role(p.h)===0||p.h===7||t%5>2.5)){
   x=-sign*(rr*.4);y=flank*rr*.52
  }
  if(Math.abs(p.x)>9.8&&Math.abs(p.y)>2.6){x=p.x;y=0}
  if(w.forge&&Math.abs(p.x)>9.4&&Math.abs(p.y)>1.12){x=p.x;y=0}

  // A ranged player can take an off-angle, but must drop when the point is lost.
  if(p.h===1&&w.n>3&&!need&&p.x*sign<-.4&&w.zone!==2-p.team&&Math.floor(t/8+seed)%2===0&&p.hp>65){
   if(w.forge){x=-sign*8.7;y=sign*(Math.abs(p.x+sign*8.7)<.65?3.8:.52)}
   else if(Math.abs(p.x)<5.6){x=-sign*(Math.abs(p.y)<(w.n===5?6.95:6)?3.13:1.25);y=sign*(w.n===5?7.65:6.7)}
   else{x=-sign*4.8;y=sign*1.42}
  }
  if(w.zone===3&&w.count[1-p.team]>w.count[p.team]&&(slot===2||slot===4&&(w.n===6||t%5>2)||slot===1&&t%5>3)){
   x=-sign*rr*.71;y=flank*rr*.4
  }
  if(p.pier&&Math.abs(p.x)>12.58&&Math.abs(p.y)>2.24){
   x=-sign*13.3;y=0
  }
  if(w.n===5&&!w.forge&&!p.pier&&w.time<9&&p.x*sign< -5.55){
   // Hold the two outer lanes through the dogleg, then turn onto the rim.
   if((slot===1||slot===2)&&Math.abs(p.y)>6.65){
    x=-sign*5.35;y=flank*8.18
   }else if(Math.abs(p.x)>12.6){
    x=-sign*9;y=flank*1.5
   }
  }
  const q=ally||target
  const aim=q?Math.atan2(q.y-p.y,q.x-p.x):Math.atan2(y-p.y,x-p.x)
  const a=aim+spread*(1+.45*drift)*(.082*Math.sin(t*4.7+phase)+.035*Math.sin(t*7.2+phase*3))
  const delta=Math.atan2(y-p.y,x-p.x)-a,move=Math.hypot(x-p.x,y-p.y)>.28?.84:0
  const skill=[d<4.2&&p.hp<275,d>7&&d<9&&style===0,!!ally||p.hp<125,
    d>3.6&&d<7&&(p.h!==3||crash(w,p,a,style,ray)),d>3.4&&d<6.3,!!ally||p.hp<105,d<7&&p.hp<300,d<5,!!ally][p.h]
  orders.push({a,pitch:q?Math.atan2(q.lift-p.lift,Math.max(1,d)):0,f:move*Math.cos(delta),r:move*Math.sin(delta),fire:!!q&&(ally!==null||d<=heroes[p.h][8]),skill,alt:[d<6,d<5,!!ally||p.hp<125,d<4,d<5,!!ally||d<5,d<7&&p.hp<250,d<4&&p.hp<180,d<5||!!ally][p.h],ultimate:d<[5,13,6,5,9,6,6,4,7][p.h]})
  if(w.n===5&&!w.forge&&p.h===0){
   orders[i].alt=d<=3.8
   orders[i].block=d>3.2&&d<16&&!p.active
   if(orders[i].block)orders[i].skill=false
  }
  if(p.h===4&&crossing)crossing(w,p,orders[i],ray)
  if(p.h===0&&p.counterUntil>w.time){
   // Save the push for a contested edge or for peeling a teammate.
   const r=target?Math.hypot(target.x,target.y):Infinity
   const edge=r<rr&&r>rr-1.55&&Math.hypot(target.x+1.6*Math.cos(a),target.y+1.6*Math.sin(a))>=rr
   const peel=target&&w.players.some(f=>f!==p&&f.team===p.team&&!f.dead&&
    f.hp<heroes[f.h][4]*.72&&dist(f,target)<2.65&&sight(f,target)&&sight(f,p)&&
    (target.x-f.x)*Math.cos(a)+(target.y-f.y)*Math.sin(a)>0)
   orders[i].skill=!!(edge||peel)
  }
 }
 if(escort)for(let team=0;team<2;team++)if(plans[team]===1)escort(w,orders,team,ray)
 return orders
}
const cpuOrders=new WeakMap(),recentHits=new WeakMap()
function recapHit(q,p,amount,time){
 let log=recentHits.get(q)
 if(!log){log=[];recentHits.set(q,log)}
 while(log.length&&time-log[0].t>5)log.shift()
 log.push({h:p.h,d:-amount,t:time,x:!!p.ult})
}
function deathSummary(q,killer,time){
 const log=recentHits.get(q)||[],totals={}
 for(const hit of log){
  const row=totals[hit.h]??={h:hit.h,d:0,x:false}
  row.d+=hit.d;row.x||=hit.x
 }
 recentHits.delete(q)
 return {killer:killer.h,span:time-(log[0]?.t??time),focus:!!q.pressure,rows:Object.values(totals).sort((a,b)=>b.d-a.d)}
}
// The final tick uses the dominant incoming path relative to the victim's facing.
// Evaluate allies after all eliminations to avoid order-dependent sight reports.
function fallPosition(w,q){
 const offset=Math.atan2(Math.sin(q.from-q.a),Math.cos(q.from-q.a))
 const bearing=Math.round(offset*180/Math.PI)
 const others=w.players.filter(p=>p!==q&&p.team===q.team&&!p.dead&&role(p.h)===2)
 const seen=others.filter(p=>sight(p,q))
 const lane=!others.length?'down':!seen.length?'blocked':
  seen.some(p=>dist(p,q)<=heroes[p.h][8])?'clear':'far'
 return {bearing,lane,veil:q.active>0&&q.h===0?(q.veilHit?'held':'bypass'):null,
  onPoint:Math.hypot(q.x,q.y)<w.radius}
}
function recovery(q,n){return q.pressure>0?n*.7:n}
// Symmetric soft capsules. Resolve after movement, before targeting.
function separate(ready,slice){
 for(let pass=0;pass<(slice?4:2);pass++)for(let i=0;i<ready.length;i++){
  const a=ready[i].p
  for(let j=i+1;j<ready.length;j++){
   const b=ready[j].p,gap=a.team===b.team?(slice?1.36:1.26):1.68
   let dx=a.x-b.x,dy=a.y-b.y,d2=dx*dx+dy*dy
   if(d2>=gap*gap||Math.abs(a.lift-b.lift)>1.65)continue
   if(!d2){dx=a.uid<b.uid?-1:1;dy=0}
   const d=Math.sqrt(d2),s=(gap-d)*.49/(d||1)
   const ax=a.x,ay=a.y,bx=b.x,by=b.y
   slide(a,dx*s,dy*s);slide(b,-dx*s,-dy*s)
   // Transfer unresolved push to the free capsule when the other hits a wall.
   if(slice){
    if(a.x===ax||a.y===ay)slide(b,a.x===ax?-dx*s:0,a.y===ay?-dy*s:0)
    if(b.x===bx||b.y===by)slide(a,b.x===bx?dx*s:0,b.y===by?dy*s:0)
   }
  }
 }
}
// Shared horizontal acceleration, collision and ground resolution. Callers set
// the court geometry before stepping and supply a private pose for prediction.
function moveOnCourt(w,p,m,dt,ground,u,v,slice){
  const speed=p.h===3&&Math.hypot(p.x,p.y)>w.radius?1.12:p.h===4&&p.lift>ground+.05?1.2:p.h===5&&p.hp<87.5?1.15:1
  const s=dt*heroes[p.h][5]*speed*(p.blocking?.78:1)*(p.returning?1.33:1)*p.boost*(p.slow?(p.h===0?.815:.63):1)*(p.h===7&&p.active?1.3:1)/Math.max(1,Math.hypot(m.f,m.r))
  const tx=s*(m.f*u-m.r*v)/dt,tz=s*(m.f*v+m.r*u)/dt
  const dx=tx-p.vx,dz=tz-p.vz
  const reversing=tx*p.vx+tz*p.vz<0
  const acc=p.lift>ground+.03?15:!m.f&&!m.r?56:slice?(reversing?66:48):39
  const k=Math.min(1,acc*dt/(Math.hypot(dx,dz)||1))
  p.vx+=k*dx;p.vz+=k*dz
  const ox=p.x,oz=p.y
  slide(p,p.vx*dt,p.vz*dt)
  if(p.x===ox)p.vx=0
  if(p.y===oz)p.vz=0
  if(slice&&p.pushLeft>0){
   // Integrate a decelerating displacement, separately from steering and aim.
   // Both the server and local replay take the same steps against court walls.
   const left=Math.max(0,p.pushLeft-dt),part=(p.pushLeft**2-left**2)/.24**2
   slide(p,p.pushX*part,p.pushY*part)
   p.pushLeft=left
   if(left<1e-8){delete p.pushLeft;delete p.pushX;delete p.pushY}
  }
  const floor=floorAt(w.forge,p.x,p.y,w.n)
  p.land=Math.max(0,p.land-dt*4)
  if(p.lift<=floor){if(p.vy< -3)p.land=Math.min(1,-p.vy/6);p.lift=floor;p.vy=0}
}
// Resolve after damage so actor iteration cannot turn a simultaneous block
// into an instant counter. One deliberate central contact per Veil cast.
function resolveCounters(w,hits){
 const targets=new Map(),earned=new Set()
 for(const hit of hits){
  const {p,q,veiled,healing,cover}=hit
  if(healing||hit.blocked)continue
  if(veiled)earned.add(cover||q)
  if(!hit.counter||!(p.counterUntil>w.time))continue
  const d=dist(p,q)
  if(!d)continue
  const focus=hit.along/d
  if(focus<.94)continue
  const prev=targets.get(p)
  if(!prev||focus>prev.focus||focus===prev.focus&&(d<prev.d||d===prev.d&&q.uid<prev.hit.q.uid))
   targets.set(p,{hit,d,focus})
 }
 for(const [p,{hit,d}] of targets){
  delete p.counterUntil
  const q=hit.q
  if(hit.veiled||q.hp<=0||q.pushLeft>0)continue
  displace(w,q,(q.x-p.x)/d*1.6,(q.y-p.y)/d*1.6)
  p.counterAt=w.time
 }
 for(const p of earned)if(!p.counterSpent&&p.hp>0){
  p.counterSpent=true;p.counterUntil=w.time+2.4
 }
}
function trackObjective(w,p){
 const r=p.run
 if(!r||p.dead)return
 r.alive++
 if(p.active>0)r.ability++
 if(Math.hypot(p.x,p.y)>=w.radius)return
 r.point++
 if(w.zone!==3)return
 r.contested++
 // Removing this player would stop our score or break a tie against us.
 const lead=w.count[p.team]-w.count[1-p.team]
 if(lead===0||lead===1)r.pivotal++
}
function step(w,inputs,dt,stage=stageReturn,counters=resolveCounters){
 blocks=courtBlocks(w.forge,w.n)
 if(w.win>=0)return
 w.time+=dt;w.tick++
 const ready=[],hits=[],live=w.players,slice=blocks===basin
 if(w.plans&&live.some(p=>!p.human)&&(!cpuOrders.has(w)||w.tick%6===1))
  cpuOrders.set(w,decide(w,w.plans,17,Math.floor((w.tick-1)/6),ray,heroes))
 const commands=live.map((p,i)=>p.dead?null:p.human?inputs[i]:w.plans?cpuOrders.get(w)?.[i]:bot(w,p))
 function heal(p,q,n,signature=false){let h=Math.min(recovery(q,n),heroes[q.h][4]-q.hp);q.hp+=h;p.heal+=h
  if(p.run&&p!==q){
   p.run.healing+=h
   if(signature)p.run.goal+=h
  }
 }
 for(const [i,p] of live.entries()){
  if(p.dead){
   if((p.dead-=dt)<=0){
    revive(p);p.returning=true
    if(slice){
     p.shelter=1.25
     if(w.plans)stage(p)
    }
   }
   continue
  }
  for(let k of ['cd','active','delay','flash','hit','slow','pressure','ult','secondary','altCd'])p[k]=Math.max(0,p[k]-dt-1e-12)
  if(p.counterUntil<=w.time)delete p.counterUntil
  const m=commands[i]||{a:p.a,pitch:p.pitch,f:0,r:0}
  if(slice&&p.h===0)updateBlock(p,m,dt)
  p.a=m.a;p.pitch=Math.max(-1.2,Math.min(1.2,m.pitch||0))
  const ground=floorAt(w.forge,p.x,p.y,w.n)
  jumpStep(p,m,ground,dt)
  const u=Math.cos(p.a),v=Math.sin(p.a),cast=m.skill&&!p.cd
  if(cast){
   if(slice&&p.h===0){delete p.counterSpent;delete p.counterUntil}
   p.cd=heroes[p.h][9];p.active=[2,.24,3,.45,.55,.55,2.5,2,3][p.h]
   if(p.h===1||p.h===3||p.h===4){
    const x=p.x,y=p.y
    walkBurst(p,u,v,p.h===3?25:p.h===1?18:17,p.h===1&&m.jump&&p.vy>0)
    if(p.run){
     p.run.bursts++
     p.run.travel+=Math.hypot(p.x-x,p.y-y)
     if(ground<1&&floorAt(w.forge,p.x,p.y,w.n)>=1)p.run.climbs++
    }
   }
  }
  p.charge=Math.min(100,p.charge+dt*formats[w.n].charge)
  const kit=kits[p.h],alt=m.alt&&!p.altCd
  if(alt){p.secondary=kit[2];p.altCd=kit[1];p.alts++}
  if(p.wind>0){p.wind=Math.max(0,p.wind-dt-1e-12);if(!p.wind){p.ult=kit[4];p.ults++}}
  if(m.ultimate&&p.charge>=100&&!p.ult&&!p.wind){p.wind=.5;p.charge=0}
  if(p.returning&&(Math.abs(p.x)<8.5||m.fire||cast||alt||p.wind))p.returning=false
  moveOnCourt(w,p,m,dt,ground,u,v,slice)
  if(p.shelter){
   const inSpawn=(p.team?1:-1)*p.x>=12.6
   p.shelter=inSpawn&&!m.fire&&!cast&&!alt&&!p.wind?Math.max(0,p.shelter-dt):0
  }
  ready.push({p,m,u,v,cast,alt})
 }
 if(w.plans)separate(ready,slice)
 // Resolve movement and defense before targeting. Do not cancel simultaneous actions on death.
 const wards=[]
 for(const {p,cast} of ready)if(p.active){
  if(p.h===6){
   wards.push(p)
   if(p.run&&live.some(q=>q!==p&&!q.dead&&q.team===p.team&&dist(p,q)<=3.5&&sight(p,q)))p.run.goal+=dt
  }
  if(p.h===3&&cast)for(const q of live)if(!q.dead&&q.team!==p.team&&dist(q,p)<3&&sight(p,q)){q.slow=1.2;if(p.run)p.run.goal++}
 }
 // A simultaneous blessing clears the crash before any recovery resolves.
 for(const {p,cast} of ready)if(p.h===8&&cast){
  for(const q of live)if(!q.dead&&q.team===p.team&&dist(p,q)<=5&&sight(p,q)){q.pressure=0;q.slow=0}
 }
 if(slice) tankCast(w,ready)
 fields(ready,dt,heal,slice)
 for(const {p,cast} of ready)if(p.active){
  if(p.h===2)for(const q of live)if(!q.dead&&q.team===p.team&&dist(p,q)<4&&sight(p,q))heal(p,q,23*dt,true)
  if(p.h===5&&cast){
   const ratio=q=>q.hp/heroes[q.h][4]
   let target=live.filter(q=>!q.dead&&q.team===p.team&&q!==p&&ratio(q)<1&&dist(p,q)<=9&&sight(p,q)).sort((a,b)=>ratio(a)-ratio(b)||a.uid-b.uid)[0]
   heal(p,target||p,62,true)
  }
 }
 for(const {p,m,u,v} of ready){
  if(!m.fire||p.blocking||p.delay)continue
  const [,,,,,,power,rate,range]=heroes[p.h]
  p.delay=rate/(formats[w.n].tempo[p.h]||1)/p.haste/(p.h===1&&floorAt(w.forge,p.x,p.y,w.n)>0?1.15:p.h===7&&p.hp<107.5?1.1:1)/(p.h===7&&p.active?1.3:1);p.flash=.09;p.shot++
  p.target=-1;p.amount=0;p.sweepCount=0;p.sweepDamage=0
  p.beam=Math.min(range,ray(p.x,p.y,u,v))
  if(p.pitch<0)p.beam=Math.min(p.beam,(1.42+p.lift)/-Math.tan(p.pitch))
  if(p.h===4||p.h===6){
   w.bolts.push({id:p.uid,h:p.h,x:p.x,y:p.y,z:1.42+p.lift,u,v,rise:Math.tan(p.pitch),left:p.beam,travel:0,originLift:p.lift})
   continue
  }
  const isolated=p.h===8&&!live.some(q=>q!==p&&!q.dead&&q.team===p.team&&role(q.h)===2&&dist(p,q)<=7)?1.5:1
  const cleave=melee(p.h)
  let nearest=null
  const fan=p.h===7&&!p.ult?[]:null
  for(const q of live){
   if(q===p||q.dead)continue
   const friendly=q.team===p.team
   if(!friendly&&q.shelter)continue
   if(friendly&&(role(p.h)!==2||q.hp>=heroes[q.h][4]))continue
   const dx=q.x-p.x,dy=q.y-p.y,d=Math.hypot(dx,dy),along=u*dx+v*dy
   if(d>range||along<=0||Math.abs(v*dx-u*dy)>(cleave?d*(p.h===7?.52:.78):.45)||!sight(p,q))continue
   const height=1.42+p.lift+along*Math.tan(p.pitch)-q.lift
   if(cleave?Math.abs(height-1)>1.46:height<.04||height>1.9)continue
   const hit={p,q,along,healing:friendly,power:friendly?(p.h===2?(q.hp<heroes[q.h][4]*.4?36.8:32):p.h===5?21:(p.active?56:34)*isolated):p.h===1&&!p.ult?power*Math.max(.65,1-Math.max(0,d-8)*.05):power}
   if(slice&&p.h===0&&m.skill&&!friendly)hit.counter=true
   if(fan)fan.push(hit)
   else if(cleave)hits.push(hit)
   else if(!nearest||along<nearest.along||along===nearest.along&&q.uid<nearest.q.uid)nearest=hit
  }
  if(fan?.length){
   fan.sort((a,b)=>dist(a.p,a.q)-dist(b.p,b.q)||a.q.uid-b.q.uid)
   hits.push(fan[0])
   if(fan[1])hits.push({...fan[1],power:fan[1].power*.5})
  }
  if(nearest)hits.push(nearest)
 }
 for(let i=w.bolts.length-1;i>=0;i--){
  const b=w.bolts[i],p=live.find(q=>q.uid===b.id)
  const len=Math.min(b.left,dt*(b.h===4?31:32))
  let target=null,best=Infinity
  for(const q of live){
   if(q.dead||q.shelter||q.team===p.team)continue
   const dx=q.x-b.x,dy=q.y-b.y,t=Math.min(len,Math.max(0,dx*b.u+dy*b.v)),z=b.z+t*b.rise-q.lift
   const d=dx*dx+dy*dy
   if(z<.04||z>1.92||(dx-t*b.u)**2+(dy-t*b.v)**2>.45**2||!sight(b,q))continue
   if(d<best||d===best&&q.uid<target.uid){target=q;best=d}
  }
  b.x+=len*b.u;b.y+=len*b.v;b.z+=len*b.rise;b.left-=len;b.travel=(b.travel||0)+len
  if(target)hits.push({p,q:target,backX:-b.u,backY:-b.v,travel:b.travel,originLift:b.originLift,along:0,healing:false,power:heroes[b.h][6]})
  if(target||b.left<.0001||b.z<=0)w.bolts.splice(i,1)
 }
 // Proportional credit for simultaneous contacts. Largest contribution earns the KO.
 const guards=slice&&hits.length?ready.map(a=>a.p).filter(p=>p.h===0&&(p.active>0||p.blocking)):[]
 const groups=new Map()
 for(const hit of hits){
  if(!groups.has(hit.q))groups.set(hit.q,[])
  groups.get(hit.q).push(hit)
 }
 const dead=[]
 for(const [q,list] of groups){
  let incoming=0,restored=0,best=null
  const veil=q.h===0&&(q.active>0||q.blocking)
  const other=Math.min(q.guard||1,q.active&&q.h===4?.5:wards.some(a=>a.team===q.team&&dist(a,q)<=3.5&&sight(a,q))?.65:1)
  for(const h of list){
   if(h.healing)restored+=h.power
   else{
    // A projectile can arrive after its caster moves. Use its incoming path.
    h.dx=h.backX??(h.p.x-q.x);h.dy=h.backY??(h.p.y-q.y)
    h.veiled=veil&&(!slice||veilFaces(q,h.dx,h.dy))
    if(!h.veiled&&guards.length){
     const cover=guards.find(g=>guardBetween(g,q,h))
     if(cover){
      h.cover=cover;h.veiled=h.covered=true
      cover.coverAt=w.time
     }
    }
    if(h.veiled){
     const guard=h.cover||q
     if(guard.run)guard.run.goal+=h.power*(h.p.weak||1)*(q.exposed||1)*
       (guard.blocking?other:Math.max(0,other-.25))
    }
    // Block the incoming path, including for a teammate directly behind Vael.
    if(h.veiled&&(h.cover||q).blocking){
     const guard=h.cover||q
     guard.blockHit=w.time
     h.blocked=true
     h.p.hitVeil=true
     continue
    }
    h.power*=(h.p.weak||1)*(q.exposed||1)*(h.veiled?Math.min(.25,other):other)
    incoming+=h.power
    if(!best||h.power>best.power||h.power===best.power&&h.p.uid<best.p.uid)best=h
   }
  }
  const gain=Math.min(heroes[q.h][4]-q.hp,recovery(q,restored)),loss=Math.min(q.hp+gain,incoming)
  q.hp=Math.max(0,q.hp+gain-loss)
  for(const {p,healing,power,along,veiled,blocked} of list){
   if(blocked)continue
   const amount=healing?gain*power/restored:-loss*power/incoming
   if(p.run){
    if(healing){
     p.run.healing+=amount
     if(p.h===8&&p.active)p.run.goal+=amount
    }else if(p.h===1&&Math.hypot(q.x,q.y)<w.radius)p.run.goal++
    else if(p.h===4&&Math.hypot(p.x,p.y)<w.radius)p.run.goal++
    else if(p.h===7&&p.sweepCount===1)p.run.goal++
   }
   if(healing)p.heal+=amount
   else recapHit(q,p,amount,w.time)
   if(!healing&&p.h===6&&!q.clean)q.slow=Math.max(q.slow,.35)
   if(p.h===7&&p.secondary)p.leech=(p.leech||0)-amount*.3
   if(veiled||p.hitVeil)p.hitVeil=!!veiled
   p.contact++;p.target=live.indexOf(q);p.beam=along;p.amount=amount;p.hit=.12
   if(melee(p.h)){p.sweepCount++;p.sweepDamage-=amount}
  }
  if(best){
   const pressured=!!q.pressure
   if(list.some(h=>!h.blocked&&!h.healing&&role(h.p.h)===1))q.pressure=1.25
   q.returning=false;q.hurt++;q.from=Math.atan2(best.dy,best.dx)
   if(q.h===0||best.covered||q.veilHit)q.veilHit=best.veiled
   if(best.covered)q.coveredAt=w.time
   if(q.hp<=0){q.recap=deathSummary(q,best.p,w.time);q.recap.focus=pressured;q.wind=0;dead.push(q);best.p.kills++;if(best.p.run)best.p.run.kills++}
  }
 }
 if(slice&&counters&&hits.length)counters(w,hits)
 for(const {p} of ready)if(p.leech){if(p.hp>0)heal(p,p,p.leech);p.leech=0}
 for(const q of dead){q.weak=1;q.secondary=q.ult=0;q.dead=formats[w.n].wait+(3-w.time%3)}
 for(const q of dead){
  if(slice)q.recap.position=fallPosition(w,q)
  clearCounter(q);resetBlock(q)
  q.active=0
 }
 const count=[0,0]
 for(let p of w.players)if(!p.dead&&Math.hypot(p.x,p.y)<w.radius)count[p.team]++
 w.zone=count[0]?(count[1]?3:1):count[1]?2:0
 w.count=count
 for(const p of live)if(p.run)trackObjective(w,p)
 if(w.zone===3){
  w.contestedTicks++
  if(count[0]===count[1])w.tiedTicks++
 }
 // A numerical advantage slowly earns progress during a contested fight.
 if(count[0]!==count[1]){
  const t=count[0]>count[1]?0:1
  if((w.score[t]+=dt*(w.zone===3?1.25:3))>=100){w.score[t]=100;w.win=t}
 }
}
if(typeof module!=='undefined')module.exports={strides,landmarks,jumpStep,courtSize,crashWindow,stageReturn,exitAngle,courtBlocks,pointRadius,kits,formats,floorAt,terraces,match,step,join,ray,heroes,role,lineups,comps,decide,tactics}
