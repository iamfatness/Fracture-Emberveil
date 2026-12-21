const assert=require('node:assert/strict')
const {match,join,step,heroes,kits,floorAt,formats}=require('../Web/world')
const idle={a:0,f:0,r:0}
function fixture(h,n=5){
 const w=match(n,false,[1,2]),i=join(w,h,0),p=w.players[i]
 for(const q of w.players){q.human=true;q.dead=30}
 Object.assign(p,{dead:0,x:-1,y:0})
 const foe=w.players[1],ally=w.players.filter(q=>q!==p&&q.team===0)[0]
 Object.assign(foe,{dead:0,x:1,y:0,hp:300,h:6})
 Object.assign(ally,{dead:0,x:-2,y:0,hp:100,h:0})
 function tick(m={}){step(w,{[i]:{...idle,...m}},1/60)}
 return {p,foe,ally,w,tick}
}
for(let h=0;h<9;h++){
 const {p,ally,foe,tick}=fixture(h)
 tick({alt:true,ultimate:true})
 assert.equal(p.alts,1);assert.equal(p.ults,0);assert.equal(p.altCd,kits[h][1])
 assert.ok([ally.boost>1,p.boost>1,ally.hp===138,foe.slow>0,p.guard===.6,ally.clean,p.guard===.7,p.secondary>0,ally.guard===.8][h])
 p.charge=100
 tick({alt:true,ultimate:true})
 assert.equal(p.alts,1);assert.equal(p.ults,0);assert.equal(p.wind,.5);assert.equal(p.charge,0)
 for(let j=0;j<30;j++)tick()
 assert.equal(p.ults,1)
 assert.ok([ally.guard===.55,p.haste===1.25,ally.hp>138,foe.exposed===1.2,p.haste===2,ally.hp>100,foe.weak===.75,p.ult===4,ally.haste===1.2][h])
}
for(const n of [3,5,6]){
 const {p,tick}=fixture(1,n)
 for(let i=0;i<60;i++)tick()
 assert.ok(Math.abs(p.charge-formats[n].charge)<.001)
}
for(const forge of [false,true]){
 const {p,w,tick}=fixture(1)
 w.forge=forge;p.x=forge?-8.7:0;p.y=forge?3.8:7.65
 tick();assert.equal(p.lift,forge?1.08:1.44)
 tick({jump:true});assert.ok(p.lift>1.08)
 assert.equal(floorAt(forge,0,0),0)
}
for(const hp of [127,128]){
 const {ally,tick}=fixture(2)
 ally.hp=hp;tick({fire:true,a:Math.PI})
 assert.equal(ally.hp,hp+(hp<128?36.8:32))
}
{
 const {p,tick}=fixture(7)
 p.hp=100;tick({alt:true,fire:true});assert.equal(p.hp,110.5)
}
console.log('PASS 9 secondary skills and ultimates, charge gates, terraces and healing breakpoints')
