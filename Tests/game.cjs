const assert=require('node:assert/strict'),{match,join,step,ray}=require('../Web/world')
for(const n of [3,5,6]){
 const w=match(n)
 assert.equal(w.players.length,n*2)
 for(let i=0;i<18000&&w.win<0;i++)step(w,{},1/60)
 assert.ok(w.players.some(p=>p.kills>0))
 assert.ok(w.score.some(x=>x>0))
 console.log(n,w.win,w.time)
}
const w=match(3)
assert.equal(join(w,1),2);assert.equal(join(w,1),3);assert.equal(join(w,1),-1)
assert.equal(ray(0,6,1,0),7.25)
for(let p of w.players)p.human=true
const input=w.players.map(()=>({a:0,f:0,r:0,fire:false,skill:false}))
w.players[0].x=0;w.players[1].x=1
step(w,input,.05);assert.equal(w.zone,3);assert.equal(w.score[0],0)
w.players[1].x=9;step(w,input,.05);assert.ok(w.score[0]>0)
w.players[0].hp=120;w.players[4].x=-10;w.players[4].y=0;input[4].fire=true
step(w,input,.05);assert.equal(w.players[0].hp,156.8)
const court=match(3), forge=match(6,true)
for(let round of [court,forge,court]){
 step(round,{},1/60)
 assert.equal(ray(0,6,1,0),round.forge?4.3500000000000005:7.25)
}
for(let n of [3,5,6]){
 const f=match(n,true)
 for(let j=0;j<43200&&f.win<0;j++)step(f,{},1/60)
 assert.ok(f.players.some(p=>p.kills))
 assert.ok(f.score.some(x=>x>0))
 console.log('Foundry',n,f.win,f.time)
}
