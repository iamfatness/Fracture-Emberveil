const assert=require('node:assert/strict')
const {match,step,heroes}=require(process.env.CANDIDATE?'./engine.cjs':'../Web/world')
function fixture(h=1){
 const w=match(3),p=w.players[h*2],q=w.players[h*2+1]
 w.players.forEach(o=>{o.human=true;o.dead=100})
 Object.assign(p,{x:-2,y:0,dead:0})
 Object.assign(q,{x:2,y:0,dead:0})
 return {w,p,q}
}
const idle={a:0,f:0,r:0},fire={...idle,fire:true}
for(const reverse of [false,true]){
 const {w,p,q}=fixture()
 p.hp=q.hp=13
 if(reverse)w.players.reverse()
 step(w,w.players.map(o=>o===p?fire:o===q?{...fire,a:Math.PI}:idle),1/60)
 console.log('Simultaneous lethal hits. Reverse array',reverse,'deaths',+!!p.dead,+!!q.dead)
 if(process.env.CANDIDATE)assert.ok(p.dead&&q.dead)
}
for(const reverse of [false,true]){
 const {w,p,q}=fixture(0)
 p.x=-1;q.x=1
 const input=w.players.map(o=>o===p?fire:o===q?{...idle,skill:true}:idle)
 if(reverse){w.players.reverse();input.reverse()}
 step(w,input,1/60)
 console.log('Simultaneous guard and sweep. Reverse array',reverse,'damage',320-q.hp)
 if(process.env.CANDIDATE)assert.equal(320-q.hp,9.75)
}
for(const forge of [false,true]){
 let w=match(5,forge)
 for(const t of [0,1]){
  const slot=w.players.filter(o=>o.team===t)
  assert.deepEqual(slot.map(o=>o.h),[0,1,2,1,2])
 }
}
for(const hz of [30,60,120,144]){
 const {w,p,q}=fixture()
 q.hp=99999
 for(let i=0;i<hz*10;i++)step(w,{2:fire},1/hz)
 console.log(hz+'Hz primary casts over 10s',p.shot)
}
{
 const {w,p,q}=fixture(2)
 Object.assign(p,{x:4.5,y:4})
 Object.assign(q,{team:p.team,x:7.5,y:4,hp:80})
 step(w,{4:{...fire,skill:true}},1/60)
 console.log('Sanctuary through solid cover, health gained',q.hp-80)
}
