'use strict'
// Compare return slots behind existing piers without modifying the game.
// Five revivals against one stationary perfect-aim Tala on the near rim.
const {match,step,decide,ray,heroes}=require('../../Web/world')
const assert=require('node:assert/strict')
function trial(side,plan,seed,offset,withFire){
 const w=match(5,false,[plan,plan]),sign=side?-1:1
 const group=w.players.filter(p=>p.team===side)
 const shooter=w.players[1-side]
 for(const p of w.players){p.human=true;p.dead=p.team===side?1/60:60}
 step(w,{},1/60,()=>{}) // Reference trial starts in the original open slots.
 if(offset){
  for(const p of group){
   p.y=sign*[offset,-offset,offset,-offset-1.45,offset+1.45][p.slot]
   if(!p.slot)p.x=-sign*15.9
  }
 }
 for(const p of group)for(const q of group)if(p!==q)assert.ok(Math.hypot(p.x-q.x,p.y-q.y)>=1.36)
 let all=0,any=0,visible=0,points=0
 for(let x=-5;x<=5;x+=.5)for(let y=-5;y<=5;y+=.5){
  if(Math.hypot(x,y)>=w.radius)continue
  const count=group.filter(p=>ray(x,y,p.x-x,p.y-y)>=1).length
  visible+=count;points++;all+=+(count===5);any+=+(count>0)
 }
 const exposed=visible/points
 if(withFire)Object.assign(shooter,{x:-sign*4.9,y:0,h:1,hp:heroes[1][4],dead:0})
 const entries=new Map(),shield=[]
 let knocked=0,orders
 for(let t=0;t<360;t++){
  if(t%6===0)orders=decide(w,w.plans,seed,t/6,ray,heroes)
  if(withFire){
   const nearest=group.filter(q=>!q.dead&&!q.shelter&&ray(shooter.x,0,q.x-shooter.x,q.y)>=1)
    .sort((a,b)=>a.hp-b.hp)[0]
   orders[shooter.uid]={f:0,r:0,fire:!!nearest,a:nearest?Math.atan2(nearest.y,nearest.x-shooter.x):0}
  }
  for(const p of group)if(!p.dead){
   const cmd=orders[p.uid]
   // Disable return fire and ability use to isolate path exposure.
   cmd.fire=cmd.skill=cmd.alt=cmd.ultimate=false
   if(Math.abs(p.x)>12.58&&Math.abs(p.y)>2.24){
    cmd.a=Math.atan2(-p.y,-sign*13.3-p.x)
    cmd.f=.84;cmd.r=0
   }
  }
  step(w,orders,1/60)
  for(const p of group){
   if(!p.shelter&&shield[p.slot]===undefined)shield[p.slot]=(t+1)/60
   if(p.dead)knocked++
   if(!p.dead&&!entries.has(p)&&Math.hypot(p.x,p.y)<w.radius)entries.set(p,(t+1)/60)
  }
  if(entries.size>=3||knocked)break
 }
 return {exposed,any,all,shield:shield.reduce((a,b)=>a+b,0)/5,third:entries.size>=3&&!knocked?(w.tick-1)/60:null,knocked}
}
for(const withFire of [false,true])for(const offset of [0,3.6,4.15,4.65]){
 const rows=[]
 for(let plan=0;plan<3;plan++)for(let side=0;side<2;side++)for(let j=0;j<8;j++)
  rows.push(trial(side,plan,7100001+37*j,offset,withFire))
 const mean=(r,k)=>+(r.reduce((s,p)=>s+p[k],0)/r.length).toFixed(3)
 assert.ok(rows.every(r=>r.shield>0&&r.shield<=1.27))
 const finished=rows.filter(p=>p.third!==null)
 assert.equal(rows.length,48)
 console.log({withFire,offset,exposed:mean(rows,'exposed'),any:mean(rows,'any'),all:mean(rows,'all'),shield:mean(rows,'shield'),finished:finished.length,
  third:mean(finished,'third'),ko:rows.filter(p=>p.knocked).length})
}
