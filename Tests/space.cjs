const assert=require('node:assert/strict')
const {match,step,pointRadius,heroes,floorAt}=require('../Web/world')
const tick=(w,cmd={})=>step(w,cmd,1/60)
function setup(n=5,forge=false){
 const w=match(n,forge,[0,1])
 for(const p of w.players){p.dead=40;p.human=true}
 const put=(i,x,y,h=1)=>Object.assign(w.players[i],{x,y,h,hp:heroes[h][4],dead:0})
 return {w,put}
}
for(const n of [3,5,6]){
 const {w,put}=setup(n)
 assert.equal(w.radius,pointRadius(n))
 const p=put(0,w.radius+.01,0)
 tick(w);assert.equal(w.zone,0)
 p.x-=.02;tick(w);assert.equal(w.zone,1)
 put(1,-2,0);tick(w);assert.equal(w.score[0],.05)
 put(2,0,2);tick(w);assert.ok(Math.abs(w.score[0]-(.05+1.25/60))<1e-8)
 assert.equal(w.contestedTicks,2)
 assert.equal(w.tiedTicks,1)
 assert.deepEqual(w.count,[2,1])
}
{
 const {w,put}=setup()
 const p=put(0,0,0),q=put(1,0,0)
 tick(w);assert.ok(Math.abs(p.x-q.x)>1.65)
 const cmd={0:{f:1,r:0,a:0},1:{f:1,r:0,a:Math.PI}}
 for(let k=0;k<120;k++)tick(w,cmd)
 assert.ok(q.x-p.x>1.64)
}
{
 const {w,put}=setup()
 const p=put(0,0,0)
 tick(w,{0:{a:0,f:1,r:0}})
 assert.ok(p.vx>0&&p.vx<4.7)
 for(let i=0;i<15;i++)tick(w,{0:{a:0,f:1,r:0}})
 assert.equal(p.vx,4.7)
 for(let i=0;i<8;i++)tick(w)
 assert.equal(p.vx,0)
 p.x=0;p.y=5.73
 for(let i=0;i<20;i++)tick(w,{0:{a:Math.PI/2,f:1,r:0}})
 assert.equal(floorAt(false,p.x,p.y),0)
}
{
 const {w,put}=setup()
 put(0,-2,0);const q=put(1,2,0)
 q.hp=20;q.charge=100
 tick(w,{0:{a:0,f:0,r:0,fire:true},1:{a:Math.PI,r:0,f:0,ultimate:true}})
 assert.equal(q.wind,.5)
 for(let i=0;i<9;i++)tick(w,{0:{a:0,f:0,r:0,fire:true}})
 assert.ok(q.dead&&q.recap.focus);assert.equal(q.recap.rows[0].d,20)
 assert.equal(q.wind,0)
 for(let i=0;i<380;i++)tick(w)
 assert.ok(q.returning&&!q.recap)
 tick(w,{1:{a:0,f:0,r:0,fire:true}})
 assert.equal(q.returning,false)
}
console.log('PASS capture boundaries, contested scoring, separation, acceleration, ledge, recap, interrupted cast and return')
