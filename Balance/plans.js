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
    if(p.h===2&&hp<low){low=hp;ally=q}
   }else{
    const cost=d+hp*1.2-(style===0&&q.h===2?4:0)+(style===2&&q.active&&q.h===0?4:0)
    if(cost<best){target=q;best=cost}
   }
  }
  const d=target?Math.hypot(target.x-p.x,target.y-p.y):99
  const phase=seed*2.39996+slot*1.71,t=tick*.1
  const wave=Math.sin(t*3+phase),control=w.zone===1+p.team
  let x=-sign*.65,y=lane*1.1+.38*wave
  if(p.h===0){
   if(d<3.9&&Math.hypot(target.x,target.y)<3.6){x=target.x-sign*.97;y=target.y+lane*.45}
  }else if(style===0){
   if(p.h===1){
    x=target?target.x-sign*1.1:sign*1.8
    y=lane*(Math.abs(p.x)>5?1.5:2.55)+.65*wave
   }else{x=-sign*.92;y=lane*1.45+.54*wave}
  }else if(style===1){
   x=-sign*(p.h===1?.5:1.66);y=lane*(p.h===1?1.45:.82)+.35*wave
  }else{
   x=-sign*(p.h===1?5.75:3.6)
   y=lane*(p.h===1?1.52:.78)+.38*wave
  }
  // A living team must contest even when its tank is down.
  if(p.h!==0&&!w.players.some(q=>!q.dead&&q.team===p.team&&q.h===0)&&!control){
   x=-sign*.96;y=lane*1.02+.37*wave
  }
  if(Math.abs(p.x)>6.6&&Math.abs(p.y)>1.94){x=p.x;y=0}
  const q=ally||target
  const aim=q?Math.atan2(q.y-p.y,q.x-p.x):Math.atan2(y-p.y,x-p.x)
  const a=aim+spread*sign*(.082*Math.sin(t*4.7+phase)+.035*Math.sin(t*7.2+phase*3))
  const delta=Math.atan2(y-p.y,x-p.x)-a,move=Math.hypot(x-p.x,y-p.y)>.28?.84:0
  const skill=p.h===0?d<4.2&&p.hp<275:p.h===1?style===0&&d>4&&d<7.5:!!ally||p.hp<125
  orders.push({a,f:move*Math.cos(delta),r:move*Math.sin(delta),fire:!!q&&(p.h!==0||d<=3.1),skill})
 }
 return orders
}
if(typeof module!=='undefined')module.exports={decide,tactics}
