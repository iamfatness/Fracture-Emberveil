'use strict'
// Run mirrored Basalt approaches at 60 Hz with the playable collision model.
// A clear ray from the center estimates visibility, not enemy accuracy.
const {match,join,heroes,step,ray}=require('../../Web/world')
const assert=require('node:assert/strict')
const paths={
 main:[[0,0]],
 pocket:[[12.9,1.9],[9.55,2.1],[9.55,5.6],[9.55,2.85],[5.65,2.85],[0,0]],
 shoulder:[[13,7.65],[8.9,7.96],[5.8,7.96],[4,7.65],[1.2,7.65],[0,4.8]],
}
function take(hero,side,path){
 const w=match(5,false,[1,1]),id=join(w,hero,side)
 for(const q of w.players){q.human=true;q.dead=30}
 const p=w.players[id],sx=side?1:-1,sy=Math.sign(p.y)||sx
 p.dead=0
 let seen=0,hiddenRun=0,longest=0,top=false
 for(const [x,y] of paths[path]){
  while(Math.hypot(x*sx-p.x,y*sy-p.y)>.17){
   assert.ok(w.tick<720,'stuck '+[path,hero,side,p.x,p.y,x,y])
   step(w,{[id]:{a:Math.atan2(y*sy-p.y,x*sx-p.x),f:1,r:0}},1/60)
   top ||= p.lift>=1.07
   const d=Math.hypot(p.x,p.y)
   if(ray(0,0,p.x/d,p.y/d)>=d){seen++;hiddenRun=0}
   else longest=Math.max(longest,++hiddenRun)
   if(w.count[side]){
    if(path==='shoulder')assert.ok(top)
    return [w.tick,seen,longest]
   }
  }
 }
 throw Error('missed point')
}
for(let hero=0;hero<9;hero++){
 const row=[heroes[hero][0]]
 for(const path in paths){
  const a=take(hero,0,path),b=take(hero,1,path)
  assert.deepEqual(a,b)
  row.push(a.map(t=>(t/60).toFixed(2)).join('/'))
 }
 console.log(...row)
}

function exposure(side){
 const w=match(5,false,[1,1]),targets=w.players.filter(q=>q.team===side)
 const views=Array(5).fill(0)
 let count=0,all=0,peak=0
 // Sample every half metre on the point. Check unobstructed ground-plane sight only.
 for(let x=-6.5;x<=6.5;x+=.5)for(let y=-6.5;y<=6.5;y+=.5){
  if(Math.hypot(x,y)>=w.radius)continue
  const visible=targets.filter(p=>ray(x,y,p.x-x,p.y-y)>=1)
  for(const p of visible)views[p.slot]++
  count++
  all+=+(visible.length===5)
  peak=Math.max(peak,visible.length)
 }
 return {count,views,all,peak}
}
const west=exposure(0)
assert.deepEqual(west,exposure(1))
console.log('Visible spawn slots from point',west)
