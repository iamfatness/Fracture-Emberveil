const {match,heroes,formats,step,join}=require('../../Web/world')
const assert=require('node:assert/strict')
function timed(n,forge,h,side,returning){
 const w=match(n,forge,[0,0]),id=join(w,h,side)
 for(const q of w.players){q.human=true;q.dead=50}
 const p=w.players[id]
 p.dead=returning?1/60:0
 if(returning)step(w,{},1/60)
 const start=p.x,heading=p.a
 for(let i=1;i<480;i++){
  step(w,{[id]:{a:p.pier?heading:Math.atan2(-p.y,-p.x),f:1,r:0}},1/60)
  if(w.zone===side+1)return [i/60,Math.abs(start)]
 }
 throw Error('unreachable '+[n,forge,h,side])
}
console.log('format,map,hero,spawnX,opening,returnRun,fastestTotal,averageTotal,slowestTotal')
for(const n of [3,5,6])for(const forge of [false,true])for(let h=0;h<9;h++){
 let times=[false,true].map(back=>{
  let a=timed(n,forge,h,0,back),b=timed(n,forge,h,1,back)
  assert.ok(Math.abs(a[0]-b[0])<=1/60+.00001)
  return a
 })
 const t=times[1][0]+formats[n].wait
 console.log([n,forge?'Foundry':'Basalt',heroes[h][0],times[0][1],...[times[0][0],times[1][0],t,t+1.5,t+3].map(x=>x.toFixed(2))].join(','))
}
