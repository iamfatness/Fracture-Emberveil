'use strict'
// Matched seeds and reversed spawns. Compare the same run on both revisions.
const {game}=require('./run.cjs')
const rows=[]
const start=Number(process.argv[2]||1)
for(let seed=start;seed<start+4;seed++)for(const [a,b] of [[0,1],[0,2],[1,2]])for(const side of [0,1]){
 const r=game({a,b,seed,variant:'reference',map:0},side)
 if(r.winner<0)throw Error('Round timed out')
 rows.push(r)
}
const sum=(rows,fn)=>rows.reduce((n,r)=>n+fn(r),0)
const players=rows.flatMap(r=>r.stats)
const seconds=sum(rows,r=>r.seconds)
console.log({rounds:rows.length,firstLossSeconds:sum(rows,r=>r.firstAt)/rows.length,
 deathsPerPlayerMinute:sum(players,p=>p.deaths)*6/seconds,
 aliveFraction:sum(players,p=>p.alive)/(seconds*600),
 pointFraction:sum(players,p=>p.on)/(seconds*600),
 meanRound:seconds/rows.length,
 westWins:rows.filter(r=>r.winner===0).length})
