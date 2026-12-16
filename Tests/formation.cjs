const assert=require('node:assert/strict')
const {match,decide,ray,heroes}=require('../Web/world')
function decisions(n,forge,plan,offset){
 const w=match(n,forge,[plan,plan])
 if(offset!==undefined)w.pokeOffset=offset
 // Sample uncontested movement around the point with a live tank on each side.
 for(const p of w.players){p.x=p.team?6:-6;p.y=p.slot*.3}
 return Array.from({length:25},(_,i)=>decide(w,w.plans,171,i,ray,heroes))
}
for(const n of [3,5,6])for(const forge of [false,true])for(const plan of [0,1,2]){
 const current=decisions(n,forge,plan)
 const prior=decisions(n,forge,plan,1.5)
 if(n===5&&!forge&&plan===2){
  assert.notDeepEqual(current,prior)
  assert.deepEqual(current,decisions(n,forge,plan,-.85))
  for(const [i,commands] of current.entries())for(const [j,{f,r,...other}] of commands.entries()){
   const {f:oldF,r:oldR,...before}=prior[i][j]
   // With a visible target, only movement axes may change at the same fixed pose.
   assert.deepEqual(other,before)
  }
 }else assert.deepEqual(current,prior)
}
console.log('PASS Poke formation changes only Basalt 5v5 movement at a fixed encounter')
