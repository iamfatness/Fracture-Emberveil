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
 'Blink 3m and gain brief damage resistance.',
 'Heal the weakest visible ally within 9m for 62 HP, or yourself.',
 'Reduce damage to allies within 3.5m by 35% for 2.5s.',
 'Gain 30% speed and attack rate for 2s. Fan hits two.',
 'Cleanse within 5m and enhance healing for 3s.'
]
const comps=['Dive','Brawl','Poke']
const lineups=[[3,4,5,1,2,0],[0,7,2,4,5,6],[6,1,8,7,2,3]]
const tones=[0xffd76c,0xff7835,0x52f4ff,0xff5224,0xc780ff,0x52ffac,0x62baff,0xff385f,0xff6ae4]
const role=h=>h%3, melee=h=>h===0||h===3||h===7
let blocks=[[-13,-10,13,-9],[-13,9,13,10],[-13,-9,-12,9],[12,-9,13,9]]
for(let x of [-6,6])for(let y of [-4,4])blocks.push([x-1,y-1.65,x+1,y+1.65])
for(let y of [-7,7])blocks.push([-1,y-1,1,y+1])
for(const side of [-1,1])blocks.push([side*4-0.45,side*5.9-.7,side*4+.45,side*5.9+.7])
const basalt=blocks
const foundry=basalt.slice(0,4)
for(const sign of [-1,1]){
 for(const y of [-4.1,4.1])foundry.push([sign*4-1.5,y-.8,sign*4+1.5,y+.8])
 foundry.push([-1.2,sign*5.5-1.3,1.2,sign*5.5+1.3])
 for(const y of [-6,6])foundry.push([sign*8-1,y-1,sign*8+1,y+1])
}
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
const formats={3:{charge:3.6,wait:2,tempo:{6:1.3,8:1.15}},5:{charge:3,wait:2.5,tempo:{0:.85,1:1.1,4:1.08}},6:{charge:2.6,wait:2.8,tempo:{4:1.12,5:1.08}}}
// Stepped overlooks on the side routes. Return the same boxes to the renderer.
function terraces(forge){
 const out=[]
 for(const side of [-1,1])for(let i=-4;i<=4;i++){
  const x=forge?side*1.8:0,z=side*(forge?7.35:4.35)
  out.push([x+i*.8,z,.8,forge?1.65:1.9,Math.min(3,5-Math.abs(i))*.36])
 }
 return out
}
const decks=[terraces(false),terraces(true)]
function floorAt(forge,x,y){
 if(Math.abs(y)<3.35)return 0
 for(const [u,v,a,b,h] of decks[+forge])if(Math.abs(x-u)<=a/2&&Math.abs(y-v)<=b/2)return h
 return 0
}
function fields(ready,dt,heal){
 for(const {p} of ready){p.guard=1;p.haste=1;p.boost=1;p.exposed=1;p.weak=1;p.clean=false}
 for(const {p,alt} of ready){
  if(!p.secondary&&!p.ult)continue
  for(const {p:q} of ready){
   const d=dist(p,q)
   if(d>7||!sight(p,q))continue
   if(q.team!==p.team){
    if(p.h===3&&p.secondary&&d<=4)q.slow=Math.max(q.slow,.2)
    if(p.h===3&&p.ult&&d<=5)q.exposed=1.2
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
for(const side of [-1,1])foundry.push([side*5.9-.52,side*6.45-.6,side*5.9+.52,side*6.45+.6])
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
 a:p.team?Math.PI:0,hp:heroes[p.h][4],lift:0,vy:0,pitch:0,jumping:false,slow:0,pressure:0,secondary:0,altCd:0,ult:0,boost:1,guard:1,exposed:1,weak:1,clean:false,dead:0,cd:0,active:0,delay:0,flash:0,hit:0})
}
function match(n,forge=false,plans=null){
 blocks=forge?foundry:basalt
 const w={n,forge,plans,score:[0,0],zone:0,players:[],win:-1,time:0,bolts:[],tick:0}
 for(let i=0;i<n*2;i++){
  let team=i%2,slot=i>>1
  let p={uid:i,team,slot,h:(plans?lineups[plans[team]]:[0,1,2,1,2,0])[slot],charge:0,alts:0,ults:0,kills:0,heal:0,shot:0,contact:0,hurt:0}
  revive(p);w.players.push(p)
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
   const ratio=p.hp/heroes[p.h][4]
   p.charge=0;p.secondary=0;p.ult=0;p.boost=1;p.h=h;p.hp=ratio*heroes[h][4];p.active=0;p.flash=0;p.hit=0
  }
  p.human=true
  return w.players.indexOf(p)
 }
 return -1
}
function sight(a,b){return ray(a.x,a.y,b.x-a.x,b.y-a.y)>=1}
function walkBurst(p,u,v,n){for(let j=0;j<n;j++)slide(p,u*.18,v*.18)}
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
function decide(w,plans,seed,tick,ray,heroes,spread=1){
 const orders=[]
 for(const [i,p] of w.players.entries()){
  if(p.dead){orders.push(null);continue}
  const style=plans[p.team],sign=p.team?-1:1
  const lane=[0,-1,1,1,-1,-1][p.slot],slot=p.slot
  let target=null,best=Infinity,ally=null,low=.73
  for(const q of w.players){
   if(q===p||q.dead)continue
   const dx=q.x-p.x,dy=q.y-p.y,d=Math.hypot(dx,dy)
   if(ray(p.x,p.y,dx,dy)<1)continue
   const hp=q.hp/heroes[q.h][4]
   if(q.team===p.team){
    if(p.h%3===2&&hp<low){low=hp;ally=q}
   }else{
    const cost=d+hp*1.2-(style===0&&q.h%3===2?2:0)+(style===2&&q.active&&q.h%3===0?4:0)
    if(cost<best||cost===best&&q.uid<target.uid){target=q;best=cost}
   }
  }
  const d=target?Math.hypot(target.x-p.x,target.y-p.y):99
  const phase=seed*2.39996+slot*1.71,t=tick*.1
  const wave=Math.sin(t*3+phase),control=w.zone===1+p.team
  let x=-sign*.65,y=lane*1.1+.38*wave
  if(p.h%3===0||p.h===7){
   if(d<(p.h===3?6:3.9)&&Math.hypot(target.x,target.y)<3.6){x=target.x-sign*.97;y=target.y+lane*.45}
  }else if(style===0){
   if(p.h%3===1){
    x=target?target.x-sign*(p.h===1?5.5:2.25):sign*1.8
    y=lane*(Math.abs(p.x)>5?1.5:2.55)+.65*wave
   }else{x=-sign*.92;y=lane*1.45+.54*wave}
  }else if(style===1){
   x=-sign*(p.h%3===1?.5:1.66);y=lane*(p.h%3===1?1.45:.82)+.35*wave
  }else{
   x=-sign*(p.h%3===1?4.7:3.5)
   y=lane*(p.h%3===1?1.52:.78)+.38*wave
  }
  // On the approach, vary flank depth. Adapt to the objective every push.
  const cycle=Math.floor(t/5)
  const drift=Math.sin(seed*1.753+cycle*2.18+slot*4.7+style*1.62)
  if(role(p.h)!==0&&p.h!==7){
   x+=sign*drift*.8;y+=.67*Math.sin(t*2.7+phase)
   if(w.zone===2-p.team&&t%5>1.5){x=-sign*.45;y=lane*1.05+wave*.55}
  }
  if(p.h===6){x=-sign*(w.n===3?1.15:.45);y=lane*.8+wave*.65}
  if(melee(p.h)&&target&&d<5&&Math.hypot(target.x,target.y)<5){
   x=target.x-sign*.85;y=target.y+lane*.45
  }
  // A living team must contest even when its tank is down.
  if(p.h%3!==0&&!w.players.some(q=>!q.dead&&q.team===p.team&&q.h%3===0)&&!control){
   x=-sign*.96;y=lane*1.02+.37*wave
  }
  if(Math.abs(p.x)>6.6&&Math.abs(p.y)>1.94){x=p.x;y=0}
  const q=ally||target
  const aim=q?Math.atan2(q.y-p.y,q.x-p.x):Math.atan2(y-p.y,x-p.x)
  const a=aim+spread*(1+.45*drift)*sign*(.082*Math.sin(t*4.7+phase)+.035*Math.sin(t*7.2+phase*3))
  const delta=Math.atan2(y-p.y,x-p.x)-a,move=Math.hypot(x-p.x,y-p.y)>.28?.84:0
  const skill=[d<4.2&&p.hp<275,d>7&&d<9&&style===0,!!ally||p.hp<125,
    d>3.6&&d<7,d>3.4&&d<6.3,!!ally||p.hp<105,d<7&&p.hp<300,d<5,!!ally][p.h]
  orders.push({a,pitch:q?Math.atan2(q.lift-p.lift,Math.max(1,d)):0,f:move*Math.cos(delta),r:move*Math.sin(delta),fire:!!q&&(ally!==null||d<=heroes[p.h][8]),skill,alt:[d<6,d<5,!!ally||p.hp<125,d<4,d<5,!!ally||d<5,d<7&&p.hp<250,d<4&&p.hp<180,d<5||!!ally][p.h],ultimate:d<[5,13,6,5,9,6,6,4,7][p.h]})
 }
 return orders
}
const cpuOrders=new WeakMap()
function recovery(q,n){return q.pressure>0?n*.7:n}
function step(w,inputs,dt){
 blocks=w.forge?foundry:basalt
 if(w.win>=0)return
 w.time+=dt;w.tick++
 const ready=[],hits=[],live=w.players
 if(w.plans&&live.some(p=>!p.human)&&(!cpuOrders.has(w)||w.tick%6===1))
  cpuOrders.set(w,decide(w,w.plans,17,Math.floor((w.tick-1)/6),ray,heroes))
 const commands=live.map((p,i)=>p.dead?null:p.human?inputs[i]:w.plans?cpuOrders.get(w)?.[i]:bot(w,p))
 function heal(p,q,n){let h=Math.min(recovery(q,n),heroes[q.h][4]-q.hp);q.hp+=h;p.heal+=h}
 for(const [i,p] of live.entries()){
  if(p.dead){if((p.dead-=dt)<=0)revive(p);continue}
  for(let k of ['cd','active','delay','flash','hit','slow','pressure','ult','secondary','altCd'])p[k]=Math.max(0,p[k]-dt-1e-12)
  const m=commands[i]||{a:p.a,pitch:p.pitch,f:0,r:0}
  p.a=m.a;p.pitch=Math.max(-1.2,Math.min(1.2,m.pitch||0))
  const ground=floorAt(w.forge,p.x,p.y)
  if(m.jump&&!p.jumping&&p.lift<=ground+.001)p.vy=5.35
  p.jumping=!!m.jump;p.vy-=15*dt;p.lift+=p.vy*dt
  const u=Math.cos(p.a),v=Math.sin(p.a),cast=m.skill&&!p.cd
  if(cast){
   p.cd=heroes[p.h][9];p.active=[2,.24,3,.45,.55,.55,2.5,2,3][p.h]
   if(p.h===1||p.h===3||p.h===4)walkBurst(p,u,v,p.h===3?25:p.h===1?18:17)
  }
  p.charge=Math.min(100,p.charge+dt*formats[w.n].charge)
  const kit=kits[p.h],alt=m.alt&&!p.altCd
  if(alt){p.secondary=kit[2];p.altCd=kit[1];p.alts++}
  if(m.ultimate&&p.charge>=100&&!p.ult){p.ult=kit[4];p.charge=0;p.ults++}
  const speed=p.h===3&&Math.hypot(p.x,p.y)>2.6?1.12:p.h===4&&p.lift>ground+.05?1.2:p.h===5&&p.hp<87.5?1.15:1
  const s=dt*heroes[p.h][5]*speed*p.boost*(p.slow?(p.h===0?.815:.63):1)*(p.h===7&&p.active?1.3:1)/Math.max(1,Math.hypot(m.f,m.r))
  slide(p,s*(m.f*u-m.r*v),s*(m.f*v+m.r*u))
  const floor=floorAt(w.forge,p.x,p.y)
  if(p.lift<=floor){p.lift=floor;p.vy=0}
  ready.push({p,m,u,v,cast,alt})
 }
 // Resolve movement and defense before targeting. Do not cancel simultaneous actions on death.
 const wards=[]
 for(const {p,cast} of ready)if(p.active){
  if(p.h===6)wards.push(p)
  if(p.h===3&&cast)for(const q of live)if(!q.dead&&q.team!==p.team&&dist(q,p)<3&&sight(p,q))q.slow=1.2
 }
 // A simultaneous blessing clears the crash before any recovery resolves.
 for(const {p,cast} of ready)if(p.h===8&&cast){
  for(const q of live)if(!q.dead&&q.team===p.team&&dist(p,q)<=5&&sight(p,q)){q.pressure=0;q.slow=0}
 }
 fields(ready,dt,heal)
 for(const {p,cast} of ready)if(p.active){
  if(p.h===2)for(const q of live)if(!q.dead&&q.team===p.team&&dist(p,q)<4&&sight(p,q))heal(p,q,23*dt)
  if(p.h===5&&cast){
   const ratio=q=>q.hp/heroes[q.h][4]
   let target=live.filter(q=>!q.dead&&q.team===p.team&&q!==p&&ratio(q)<1&&dist(p,q)<=9&&sight(p,q)).sort((a,b)=>ratio(a)-ratio(b)||a.uid-b.uid)[0]
   heal(p,target||p,62)
  }
 }
 for(const {p,m,u,v} of ready){
  if(!m.fire||p.delay)continue
  const [,,,,,,power,rate,range]=heroes[p.h]
  p.delay=rate/(formats[w.n].tempo[p.h]||1)/p.haste/(p.h===1&&floorAt(w.forge,p.x,p.y)>0?1.15:p.h===7&&p.hp<107.5?1.1:1)/(p.h===7&&p.active?1.3:1);p.flash=.09;p.shot++
  p.target=-1;p.amount=0;p.sweepCount=0;p.sweepDamage=0
  p.beam=Math.min(range,ray(p.x,p.y,u,v))
  if(p.pitch<0)p.beam=Math.min(p.beam,(1.42+p.lift)/-Math.tan(p.pitch))
  if(p.h===4||p.h===6){
   w.bolts.push({id:p.uid,h:p.h,x:p.x,y:p.y,z:1.42+p.lift,u,v,rise:Math.tan(p.pitch),left:p.beam})
   continue
  }
  const isolated=p.h===8&&!live.some(q=>q!==p&&!q.dead&&q.team===p.team&&role(q.h)===2&&dist(p,q)<=7)?1.5:1
  const cleave=melee(p.h)
  let nearest=null
  const fan=p.h===7&&!p.ult?[]:null
  for(const q of live){
   if(q===p||q.dead)continue
   const friendly=q.team===p.team
   if(friendly&&(role(p.h)!==2||q.hp>=heroes[q.h][4]))continue
   const dx=q.x-p.x,dy=q.y-p.y,d=Math.hypot(dx,dy),along=u*dx+v*dy
   if(d>range||along<=0||Math.abs(v*dx-u*dy)>(cleave?d*(p.h===7?.52:.78):.45)||!sight(p,q))continue
   const height=1.42+p.lift+along*Math.tan(p.pitch)-q.lift
   if(cleave?Math.abs(height-1)>1.46:height<.04||height>1.9)continue
   const hit={p,q,along,healing:friendly,power:friendly?(p.h===2?(q.hp<heroes[q.h][4]*.4?36.8:32):p.h===5?21:(p.active?56:34)*isolated):p.h===1&&!p.ult?power*Math.max(.65,1-Math.max(0,d-8)*.05):power}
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
   if(q.dead||q.team===p.team)continue
   const dx=q.x-b.x,dy=q.y-b.y,t=Math.min(len,Math.max(0,dx*b.u+dy*b.v)),z=b.z+t*b.rise-q.lift
   const d=dx*dx+dy*dy
   if(z<.04||z>1.92||(dx-t*b.u)**2+(dy-t*b.v)**2>.45**2||!sight(b,q))continue
   if(d<best||d===best&&q.uid<target.uid){target=q;best=d}
  }
  b.x+=len*b.u;b.y+=len*b.v;b.z+=len*b.rise;b.left-=len
  if(target)hits.push({p,q:target,along:0,healing:false,power:heroes[b.h][6]})
  if(target||b.left<.0001||b.z<=0)w.bolts.splice(i,1)
 }
 // Proportional credit for simultaneous contacts. Largest contribution earns the KO.
 const groups=new Map()
 for(const hit of hits){
  if(!groups.has(hit.q))groups.set(hit.q,[])
  groups.get(hit.q).push(hit)
 }
 const dead=[]
 for(const [q,list] of groups){
  let incoming=0,restored=0,best=null
  const mitigation=(q.exposed||1)*Math.min(q.guard||1,q.active&&q.h===0?.25:q.active&&q.h===4?.5:wards.some(a=>a.team===q.team&&dist(a,q)<=3.5&&sight(a,q))?.65:1)
  for(const h of list){
   if(h.healing)restored+=h.power
   else{
    h.power*=h.p.weak||1;incoming+=h.power
    if(!best||h.power>best.power||h.power===best.power&&h.p.uid<best.p.uid)best=h
   }
  }
  const gain=Math.min(heroes[q.h][4]-q.hp,recovery(q,restored)),loss=Math.min(q.hp+gain,incoming*mitigation)
  q.hp=Math.max(0,q.hp+gain-loss)
  for(const {p,healing,power,along} of list){
   const amount=healing?gain*power/restored:-loss*power/incoming
   if(healing)p.heal+=amount
   if(!healing&&p.h===6&&!q.clean)q.slow=Math.max(q.slow,.35)
   if(p.h===7&&p.secondary)p.leech=(p.leech||0)-amount*.3
   p.contact++;p.target=live.indexOf(q);p.beam=along;p.amount=amount;p.hit=.12
   if(melee(p.h)){p.sweepCount++;p.sweepDamage-=amount}
  }
  if(best){
   if(list.some(h=>!h.healing&&role(h.p.h)===1))q.pressure=1.25
   q.hurt++;q.from=Math.atan2(best.p.y-q.y,best.p.x-q.x)
   if(q.hp<=0){dead.push(q);best.p.kills++}
  }
 }
 for(const {p} of ready)if(p.leech){if(p.hp>0)heal(p,p,p.leech);p.leech=0}
 for(const q of dead){q.weak=1;q.secondary=q.ult=0;q.dead=formats[w.n].wait+(3-w.time%3);q.active=0}
 const count=[0,0]
 for(let p of w.players)if(!p.dead&&Math.hypot(p.x,p.y)<2.6)count[p.team]++
 w.zone=count[0]?(count[1]?3:1):count[1]?2:0
 if(w.zone===1||w.zone===2){
  let t=w.zone-1
  if((w.score[t]+=dt*3)>=100){w.score[t]=100;w.win=t}
 }
}
if(typeof module!=='undefined')module.exports={kits,formats,floorAt,terraces,match,step,join,ray,heroes,role,lineups,comps,decide,tactics}
