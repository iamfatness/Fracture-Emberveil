const assert=require('node:assert/strict')
const {match,join,step,heroes}=require('../Web/world')
const stand={a:0,f:0,r:0}
function setup(h){
 const w=match(5,false,[0,1])
 const id=join(w,h,0),p=w.players[id]
 for(const q of w.players){q.human=true;q.dead=40}
 function place(q,x,y=0){
  Object.assign(q,{x,y,dead:0,hp:heroes[q.h][4]})
  return q
 }
 place(p,0)
 const tick=(cmd={},other={})=>step(w,{[id]:{...stand,...cmd},1:{...stand,...other}},1/60)
 return {w,id,p,tick,enemy:()=>place(w.players[1],3),ally:()=>place(w.players.find(q=>q!==p&&!q.team),2)}
}
{
 const {w,p,id,tick,enemy,ally}=setup(0)
 tick()
 assert.equal(p.run.pivotal,0)
 const q=enemy()
 q.h=1
 tick({block:true},{a:Math.PI,fire:true})
 assert.equal(p.run.goal,13)
 assert.equal(p.run.pivotal,1)
 ally()
 tick()
 assert.equal(p.run.pivotal,2)
 Object.assign(w.players[8],{x:-3,y:0,dead:0})
 tick()
 assert.equal(p.run.pivotal,2)
 assert.equal(p.run.contested,3)
 assert.equal(p.run.point,4)
 assert.equal(JSON.stringify(w).includes('"run"'),false)
 p.human=false
 assert.equal(join(w,0,0),id)
 assert.equal(p.run.point,0)
 assert.equal(p.run.goal,0)
}
for(const h of [2,5,8]){
 const {p,tick,ally}=setup(h)
 const a=ally()
 a.hp-=10
 tick({skill:true,fire:h===8})
 for(let i=0;i<40;i++)tick()
 assert.ok(Math.abs(p.run.goal-10)<1e-6)
 assert.ok(Math.abs(p.run.healing-10)<1e-6)
 assert.ok(p.run.ability>0)
}
for(const h of [1,3,4,6,7]){
 const {w,p,tick,enemy,ally}=setup(h)
 const q=enemy()
 if(h===3)q.x=6.5
 if(h===6)ally()
 if(h===7)Object.assign(w.players[3],{x:3,y:1.5,dead:0})
 tick({fire:h!==6,skill:h===3||h===6})
 for(let j=0;j<10;j++)tick()
 assert.ok(p.run.goal>0,heroes[h][0])
}
console.log('PASS all nine goals, contested margins, fresh slots, effective healing and privacy')
