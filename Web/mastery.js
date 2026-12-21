// Each hero earns one mark per completed objective, up to two per match.
// Progress is device-local and never sent with inputs or included in replays.
const trials=[
 ['Dawnkeeper','Prevent damage with Veil or shield',150],
 ['Sunstriker','Hit enemies standing on the ring',18],
 ['Lightbearer','Heal allies with Sanctuary',100],
 ['Faultbreaker','Catch enemies in Rift Crash',4],
 ['Veilrunner','Land darts while on the ring',10],
 ['Lifebinder','Heal allies with Life Thread',120],
 ['Winterguard','Cover allies with Ice Ward (seconds)',6],
 ['Bladesong','Land multi-target sweeps',3],
 ['Starcaller','Heal with primary fire during Star Blessing',90]
]
const tiers=[0,1,5,15,30]
const masteryKey='fracture.mastery.v1'
function readMastery(){
 let raw={}
 try{raw=JSON.parse(localStorage.getItem(masteryKey))||{}}catch{}
 return trials.map((_,h)=>{
  const row=raw[h]||{}
  const value=k=>Number.isSafeInteger(row[k])&&row[k]>=0?row[k]:0
  return {marks:value('marks'),rounds:value('rounds'),wins:value('wins'),best:value('best')}
 })
}
let records=readMastery(),volatileMastery=false
function masteryRank(marks){return tiers.filter(t=>t<=marks).length-1}
// Earn the introductory badge before asking for longer holds and repeat plays.
function goalFor(h){
 const tier=masteryRank(records[h].marks)
 const advanced=[1800,160,160,10,80,400,20,7,900][h]
 const task=Math.round(trials[h][2]+(advanced-trials[h][2])*[0,.25,.6,1,1][tier])
 return {task,hold:[5,10,15,20,20][tier]}
}
let roundGoal
function updateMastery(h,run,win){
 if(!volatileMastery)records=readMastery()
 const row=records[h],before=masteryRank(row.marks)
 const marks=Number(run.goal+1e-8>=roundGoal.task)+Number(run.pivotal>=roundGoal.hold*60)
 row.marks+=marks
 row.rounds++
 if(win)row.wins++
 row.best=Math.max(row.best,run.pivotal)
 try{localStorage.setItem(masteryKey,JSON.stringify(records))}catch{volatileMastery=true}
 return {marks,unlocked:before<masteryRank(row.marks)}
}
function showMastery(h){
 const [title,task]=trials[h],row=records[h],rank=masteryRank(row.marks)
 const label=rank?heroes[h][0]+' · '+title+' '+['','I','II','III','IV'][rank]:heroes[h][0]+' mastery'
 const next=tiers[rank+1]
 $('#trialName').textContent=label
 $('#trialCount').textContent=row.marks+(next?' / '+next:'')+' marks'
 const bar=$('#trialBar')
 bar.max=next||tiers.at(-1)
 bar.value=Math.min(row.marks,bar.max)
 const nextGoal=goalFor(h)
 $('#trialTask').textContent='◆ '+task+' ('+nextGoal.task+')'
 $('#trialHold').textContent='◆ Contest at a tie or one-player lead for '+nextGoal.hold+'s'
 $('#trialRecord').textContent='Wins '+row.wins+' / '+row.rounds+' · Best hold '+(row.best/60).toFixed(1)+'s · '+(volatileMastery?'Session only':'Saved locally')
}
function refreshBadges(){
 document.querySelectorAll('.hero').forEach((el,h)=>{
  const rank=masteryRank(records[h].marks)
  el.querySelector('.insignia').textContent='◆'.repeat(rank)
 })
}
function contributionText(h,r){
 const seconds=n=>(Math.floor(n/6)/10).toFixed(1)+'s'
 const progress=Math.floor(r.goal+1e-8)+' / '+roundGoal.task
 return trials[h][1]+' '+progress+' · Held tie or +1 '+seconds(r.pivotal)+' / '+roundGoal.hold+'s · Contested '+seconds(r.contested)+' · Allies healed '+Math.round(r.healing)+' · E active '+seconds(r.ability)+(r.bursts?' · '+r.climbs+' climbs in '+r.bursts+' bursts':'')
}
function finishMastery(){
 if(!tape||tape.settled||w.win<0)return
 const p=w.players[id],r=p.run
 if(!r)return
 tape.settled=true
 const result=updateMastery(p.h,r,w.win===p.team)
 refreshBadges()
 showMastery(p.h)
 msg.textContent+=' · '+(result.unlocked?'Unlocked '+$('#trialName').textContent:result.marks?'+'+result.marks+' mastery mark'+(result.marks===1?'':'s'):'Review your goals')
}
