const assert=require('node:assert/strict')
const {match,step}=require('../Web/world')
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
 p.delay=0;q.hp=10;tick();assert.equal(p.kills,1);assert.equal(q.dead,4)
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
 q.x=7;q.y=4;p.x=4;p.y=4;p.delay=0;tick();assert.equal(q.hp,187)
}
{
 const {p,q,m,tick}=setup(0);q.x=-1;m.skill=true;tick()
 assert.ok(p.active>0);assert.equal(q.hp,281)
}
console.log('PASS pitch, legacy aim, hit confirmation, elimination, jump, recovery, healing, cover and sweep')
