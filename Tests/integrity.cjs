const assert=require('node:assert/strict')
const {match,step,heroes}=require('../Web/world')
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
 assert.ok(p.dead&&q.dead)
}
for(const reverse of [false,true]){
 const {w,p,q}=fixture(0)
 p.x=-1;q.x=1
 const input=w.players.map(o=>o===p?fire:o===q?{...idle,skill:true}:idle)
 if(reverse){w.players.reverse();input.reverse()}
 step(w,input,1/60)
 console.log('Simultaneous guard and sweep. Reverse array',reverse,'damage',320-q.hp)
 assert.equal(320-q.hp,9.75)
}
for(const forge of [false,true]){
 let w=match(5,forge)
 for(const t of [0,1]){
  const slot=w.players.filter(o=>o.team===t)
  assert.deepEqual(slot.map(o=>o.h),[0,1,2,1,2])
 }
}
{
 const {w,p,q}=fixture(2)
 Object.assign(p,{x:4.5,y:4})
 Object.assign(q,{team:p.team,x:7.5,y:4,hp:80})
 step(w,{4:{...fire,skill:true}},1/60)
 assert.equal(q.hp,80)
 console.log('Sanctuary through solid cover, health gained',q.hp-80)
}
const {join,lineups,role}=require('../Web/world')
for(const n of [3,5,6])for(const a of [0,1,2])for(const b of [0,1,2]){
 const w=match(n,false,[a,b])
 for(const t of [0,1]){
  const picks=w.players.filter(o=>o.team===t).map(o=>o.h)
  assert.deepEqual(picks,lineups[[a,b][t]].slice(0,n))
  assert.deepEqual(picks.map(role),[0,1,2,1,2,0].slice(0,n))
  for(const h of picks){assert.ok(join(w,h,t)>=0);assert.equal(join(w,h,t),-1)}
 }
}
{
 const w=match(3,false,[0,2]),p=w.players[0]
 p.cd=4;p.hp=145
 assert.equal(join(w,0,0),0)
 assert.equal(p.hp,160);assert.equal(p.cd,4)
 assert.equal(join(w,6,0),-1)
}
for(let h=0;h<9;h++){
 const {w,p,q}=fixture()
 Object.assign(p,{h,hp:heroes[h][4]})
 q.hp=100
 if(h===4)q.x=4
 if(h===5||h===8)q.team=p.team
 if(h===7||h===0)q.x=.5
 step(w,{2:{...fire,skill:true},3:h===6?{...fire,a:Math.PI}:idle},1/60)
 assert.equal(p.cd,heroes[h][9]);assert.equal(p.shot,1)
 if(h===0)assert.equal(q.hp,61)
 if(h===1)assert.ok(Math.abs(p.x-1.24)<.01)
 if(h===2)assert.equal(q.hp,83)
 if(h===3)assert.equal(q.slow,1.2)
 if(h===4||h===6){
  assert.equal(w.bolts.length,1);assert.equal(q.hp,100)
  if(h===6)assert.ok(Math.abs(p.hp-291.55)<.001)
  for(let i=0;i<15;i++)step(w,{},1/60)
  assert.equal(q.hp,100-heroes[h][6])
 }
 if(h===5)assert.equal(q.hp,155)
 if(h===7){assert.ok(p.delay<.28);assert.equal(q.hp,65)}
 if(h===8)assert.equal(q.hp,155)
}
console.log('PASS all hero casts, traveling hits, lineups, role locks and swaps')
const html=require('fs').readFileSync(__dirname+'/../Web/index.html','utf8')
const local=new Function('step','keys','let fireTap,jumpTap,abilityTap;'+html.slice(html.indexOf('let accumulator=0'),html.indexOf('function start(i)'))+';return tickLocal')(step,{KeyF:1})
for(const hz of [30,60,120,144]){
 const {w,p,q}=fixture()
 q.hp=99999
 for(let i=0;i<hz*10;i++)local(w,2,{...fire},1/hz)
 assert.equal(w.tick,600);assert.equal(p.shot,75)
 console.log(hz+'Hz primary casts over 10s',p.shot)
}
