const assert=require('node:assert/strict')
const {match,step,courtBlocks,floorAt,ray}=require('../Web/world')
const dt=1/60
function fixture(){
 const w=match(5,false,[1,1])
 for(const p of w.players){p.human=true;p.dead=90}
 return w
}
assert.equal(match(5,true).radius,4.65)
assert.equal(match(5,false).radius,6.25)
for(const n of [3,5,6]){
 const w=match(n,false)
 assert.equal(floorAt(false,0,6.5,n),n===5?0:1.08)
 assert.equal(floorAt(false,0,7.9,n),n===5?1.08:0)
 for(let i=0;i<360;i++){
  const a=i*Math.PI/180
  assert.equal(floorAt(false,w.radius*Math.cos(a),w.radius*Math.sin(a),n),0)
 }
}
assert.equal(courtBlocks(false,3),courtBlocks(false,6))
match(5,false) // Select the 5v5 collision layout for ray queries.
for(const side of [-1,1]){
 assert.equal(ray(side*14.4,0,-side,0),40.8)
 assert.ok(ray(side*14.4,2.85,-side,0)<3)
 for(const flank of [-1,1]){
  // Follow the long outside route up the steps on foot, then drop onto point.
  const w=fixture(),i=side===1?1:0,p=w.players[i]
  p.dead=0;p.x=14.4*side
  let ticks=0
  for(const [x,y] of [[14.4,7.98],[5.6,7.98],[5.6,7.65],[0,7.65],[0,4.9]]){
   while(Math.hypot(x*side-p.x,y*flank-p.y)>.16){
    assert.ok(++ticks<600,'Vael must reach point in under ten seconds')
    step(w,{[i]:{a:Math.atan2(y*flank-p.y,x*side-p.x),f:1,r:0}},dt)
   }
   if(!x&&y===7.65)assert.equal(floorAt(false,p.x,p.y),1.08)
  }
  assert.equal(w.count[i],1)
  console.log('Vael outer route',side,flank,ticks,'ticks')
 }
}
{
 const w=fixture(),[p,q]=w.players
 p.dead=dt
 Object.assign(q,{x:-10,y:0,h:1,dead:0})
 step(w,{},dt)
 // Keep an open line to the returning tank on the protected side of the pier.
 Object.assign(q,{x:p.x,y:p.y+2.5})
 const fire={a:-Math.PI/2,f:0,r:0,fire:true}
 step(w,{1:fire},dt)
 assert.equal(p.hp,320)
 assert.ok(p.shelter>0)
 q.delay=0
 step(w,{0:{...fire,a:0},1:fire},dt)
 assert.equal(p.shelter,0)
 assert.equal(p.hp,307)
}
{
 const w=fixture(),[p,q]=w.players
 Object.assign(p,{dead:0,x:-26.06,y:0})
 Object.assign(q,{dead:0,x:-25.95,y:0})
 step(w,{},dt)
 assert.ok(q.x-p.x>1.67&&p.x>=-26.07)
}
{
 const w=fixture(),p=w.players[0]
 Object.assign(p,{dead:0,x:0,y:0})
 const strafe=r=>step(w,{0:{a:0,f:0,r}},dt)
 for(let j=0;j<8;j++)strafe(1)
 assert.equal(p.vz,3.4)
 for(let j=0;j<4;j++)strafe(-1)
 assert.ok(p.vz<0)
}
console.log('PASS Basalt route symmetry, respawn shelter, wall separation and strafe reversal')

