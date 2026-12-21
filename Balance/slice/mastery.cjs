'use strict'
// Measure trial accessibility under existing bot policies. No player data.
const {match,join,step,decide,ray,heroes}=require('../../Web/world')
const vm=require('node:vm'),fs=require('node:fs')
const [trials,advanced]=vm.runInNewContext(fs.readFileSync(require.resolve('../../Web/mastery'),'utf8')+';[trials,trials.map((_,h)=>{records[h].marks=15;return goalFor(h)})]')
const rows=heroes.map(([hero])=>({hero,n:0,advanced:0,goals:0,holds:0,active:0,alive:0,heal:0}))
let seconds=0,contested=0,rounds=0
for(let seed=1;seed<=4;seed++)for(const plans of [[0,1],[1,0],[0,2],[2,0],[1,2],[2,1]]){
 const w=match(5,false,plans)
 for(const p of w.players)join(w,p.h,p.team)
 let commands
 while(w.win<0&&w.time<720){
  if(w.tick%6===0)commands=decide(w,plans,seed,w.tick/6,ray,heroes)
  step(w,commands,1/60)
 }
 if(w.win<0)throw Error('Timeout')
 rounds++;seconds+=w.time;contested+=w.contestedTicks/60
 for(const {h,run:r} of w.players){
  const row=rows[h]
  row.n++
  row.goals+=Number(r.goal+1e-8>=trials[h][2])
  row.advanced+=Number(r.goal+1e-8>=advanced[h].task)
  row.holds+=Number(r.pivotal>=300)
  row.active+=r.ability
  row.alive+=r.alive
  row.heal+=r.healing
 }
}
console.log({rounds,meanSeconds:seconds/rounds,contestedFraction:contested/seconds})
console.table(rows.map(r=>({hero:r.hero,n:r.n,goals:r.goals,advanced:r.advanced,holds:r.holds,uptime:(100*r.active/r.alive).toFixed(1),allyHealing:Math.round(r.heal/r.n)})))
