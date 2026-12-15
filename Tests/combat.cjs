const assert=require('node:assert/strict')
const {match,step}=require(process.env.CANDIDATE?'../Balance/engine.cjs':'../Web/world')
function setup(hero=1){
 const w=match(3),p=w.players[hero*2],q=w.players[1],m={a:0,f:0,r:0,fire:true}
 for(let unit of w.players)unit.human=true
 Object.assign(p,{x:-3,y:0});Object.assign(q,{x:3,y:0})
 const tick=()=>step(w,{[hero*2]:m},1/60)
 return {w,p,q,m,tick}
}
{
 const {p,q,m,tick}=setup()
 m.pitch=.76;tick();assert.equal(p.shot,1);assert.equal(q.hp,320)
 m.pitch=-.9;p.delay=0;tick();assert.equal(q.hp,320)
 delete m.pitch;p.delay=0;tick();assert.equal(q.hp,307)
 assert.equal(p.contact,1);assert.equal(p.amount,-13);assert.equal(q.hurt,1)
 p.delay=0;q.hp=10;tick();assert.equal(p.kills,1);assert.ok(q.dead>=2.55&&q.dead<=5.55)
}
{
 const {p,m,tick}=setup();m.fire=false;m.jump=true;tick()
 assert.ok(p.vy>0);const z=p.lift
 for(let i=0;i<85;i++)tick()
 assert.equal(p.lift,0)
 m.jump=false;tick();m.jump=true;tick();assert.equal(p.lift,z)
}
{
 const {p,q,m,tick}=setup(2);q.team=p.team;q.hp=155
 tick();assert.equal(p.amount,32);assert.equal(q.hp,187)
 q.x=10;q.y=6;p.x=7;p.y=6;p.delay=0;tick();assert.equal(q.hp,187)
}
{
 const {p,q,m,tick}=setup(0);q.x=-1;m.skill=true;tick()
 assert.ok(p.active>0);assert.equal(q.hp,281)
}
console.log('PASS pitch, legacy aim, hit confirmation, elimination, jump, recovery, healing, cover and sweep')
{
 const {w,p,q,tick}=setup(0)
 q.x=-1
 Object.assign(w.players[3],{x:-1,y:.7,hp:12})
 tick()
 assert.equal(p.sweepCount,2)
 assert.equal(p.sweepDamage,51)
 assert.equal(p.kills,1)
 p.delay=0;q.x=9;tick()
 assert.equal(p.sweepCount,0);assert.equal(p.sweepDamage,0);assert.equal(p.contact,2)
}
{
 const {p,q,tick}=setup(0)
 q.x=-1;q.active=1;tick()
 assert.equal(p.sweepDamage,9.75);assert.equal(p.sweepCount,1)
}
console.log('PASS sweep totals, overkill, miss reset and guard reduction')
