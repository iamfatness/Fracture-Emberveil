'use strict'
const assert=require('node:assert/strict')
const {match,step,ray,heroes}=require('../Web/world')
const dt=1/60
function fixture(h,n=5,forge=false){
 const w=match(n,forge)
 for(const p of w.players){p.dead=40;p.human=true}
 const place=(i,x,y=0,hero=1)=>Object.assign(w.players[i],{dead:0,x,y,h:hero,hp:heroes[hero][4]})
 const p=place(0,0,0,h)
 const cast=(a=0,enemy)=>step(w,[{a,f:0,r:0,alt:true},enemy],dt)
 const settle=()=>{for(let i=0;i<16;i++)step(w,{},dt)}
 return {w,p,place,cast,settle}
}
for(const side of [-1,1]){
 const {place,cast,settle,p}=fixture(0)
 const front=place(1,2*side),friend=place(2,3*side),rear=place(3,-2*side)
 cast(side===1?0:Math.PI)
 settle()
 assert.ok(Math.abs(front.x-4*side)<1e-6)
 assert.equal(friend.x,3*side)
 assert.equal(rear.x,-2*side)
 assert.equal(friend.boost,1.25)
 assert.equal(p.alts,1)
 assert.ok(ray(2*side,4.1,side,0)<2)
 assert.ok(ray(2*side,2.8,side,0)>6)
}
{
 const {place,cast,settle}=fixture(3)
 const q=place(1,3.5),other=place(3,3.9)
 cast();settle()
 assert.ok(Math.abs(q.x-2)<1e-6)
 assert.equal(other.x,3.9)
 assert.ok(other.slow>0)
 cast()
 assert.equal(other.pushLeft,undefined)
}
{
 const {place,cast,p}=fixture(6)
 const q=place(1,3)
 cast(0,{a:Math.PI,f:0,r:0,fire:true})
 assert.ok(q.slow>0)
 assert.equal(q.weak,.8)
 assert.ok(Math.abs(p.hp-(300-13*.8*.7))<1e-6)
}
for(const h of [0,3,6]){
 const {p,place,cast}=fixture(h)
 p.x=2.8;p.y=4.1
 const q=place(1,5.7,4.1)
 cast()
 assert.equal(q.pushLeft,undefined)
 assert.equal(q.weak,1)
 assert.equal(q.slow,0)
 for(const [n,forge] of [[3,false],[6,false],[5,true]]){
  const other=fixture(h,n,forge),enemy=other.place(1,3)
  other.cast()
  assert.equal(enemy.pushLeft,undefined)
  assert.equal(enemy.weak,1)
 }
}
{
 const {place,cast}=fixture(0)
 const q=place(1,3,0,0)
 cast(0,{a:Math.PI,f:0,r:0,skill:true})
 assert.equal(q.pushLeft,undefined)
}
{
 const {p,place,cast,settle}=fixture(0)
 p.y=4.1
 const q=place(1,3,4.1)
 cast();settle()
 assert.ok(q.x>3&&q.x<=3.395)
}
console.log('PASS mirrored cover, shove, pull, Rime, shields, walls and format isolation')
