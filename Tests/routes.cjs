const assert=require('node:assert/strict')
const {match,step,heroes,landmarks,floorAt}=require('../Web/world')
function solo(h,forge=false){
 const w=match(5,forge),p=w.players[0]
 for(const q of w.players){q.dead=99;q.human=true}
 Object.assign(p,{dead:0,h,hp:heroes[h][4],x:0,y:5.8})
 const tick=(m={})=>step(w,[{a:Math.PI/2,f:1,r:0,...m}],1/60)
 return {w,p,tick}
}
for(const forge of [false,true])for(const mark of landmarks(forge,5))for(const side of [-1,1])for(let h=0;h<9;h++){
 const {p,tick}=solo(h,forge)
 // Approach from the low end of the steps, with no cooldowns.
 p.x=mark.x-(forge?0:4.25)*side
 p.y=mark.y-(forge?3.2:0)*side
 for(let j=0;j<120&&Math.hypot(mark.x-p.x,mark.y-p.y)>.14;j++)
  tick({a:Math.atan2(mark.y-p.y,mark.x-p.x)})
 assert.ok(Math.hypot(mark.x-p.x,mark.y-p.y)<.15,heroes[h][0]+mark.name)
 assert.equal(p.lift,forge?1.08:1.44)
 assert.equal(p.cd,0)
}
for(let h=0;h<9;h++){
 const {p,tick}=solo(h)
 for(let i=0;i<35;i++)tick({jump:true})
 assert.equal(p.y>6.7,h===4||h===5,heroes[h][0])
}
for(const [h,meters] of [[1,3.24],[3,4.5],[4,3.06]]){
 const {p,tick}=solo(h)
 p.y=0
 tick({skill:true,f:0})
 assert.ok(Math.abs(p.y-meters)<1e-6)
 assert.equal(p.cd,heroes[h][9])
 tick({skill:true,f:0})
 assert.ok(Math.abs(p.y-meters)<1e-6)
 const wall=solo(h)
 Object.assign(wall.p,{x:4.35,y:2.5})
 wall.tick({skill:true,jump:true})
 assert.ok(wall.p.y<3)
 assert.equal(wall.p.cd,heroes[h][9])
}
for(const jump of [false,true]){
 const {p,tick}=solo(1)
 p.y=4.4
 tick({jump,skill:true,f:0})
 assert.equal(p.lift,jump?1.44:0)
 assert.equal(p.cd,4)
}
console.log('PASS 72 stair climbs, direct jump gates, vault, collision and cooldown cost')
