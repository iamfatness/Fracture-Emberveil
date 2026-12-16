'use strict'
// Matched opening only. One Brawl player makes the change using allied positions.
const {game,jobs}=require('./run.cjs')
const {observer}=require('./exchange.cjs')
const assert=require('node:assert/strict')
function timing(w,orders,team,mode){
 if(w.time>=6)return
 const p=w.players.find(p=>p.team===team&&p.h===4)
 const tank=w.players.find(p=>p.team===team&&p.h===0)
 if(!p||p.dead||!tank)return
 const cmd=orders[p.uid]
 const lead=(p.x-tank.x)*(team?-1:1)
 if(mode==='save'||mode==='stage'&&(lead> -2||tank.dead))cmd.skill=false
 if(mode==='stage'&&lead>-.75){
  // Keep the original aim and lateral input. Remove only the forward world component.
  const c=Math.cos(cmd.a),s=Math.sin(cmd.a)
  const dx=cmd.f*c-cmd.r*s
  if(dx*(team?-1:1)>0){cmd.f-=dx*c;cmd.r+=dx*s}
 }
}
function compare(split){
 const n={train:60,reserve:12,confirm:24}[split]
 const result={}
 for(const j of jobs(n,'pilot',split,split==='confirm'?34000000:31000000).filter(j=>!j.map&&(j.a===1||j.b===1)&&(split!=='confirm'||j.a+j.b===3))){
  const name=j.a+j.b===3?'Poke':'Dive'
  const rows=result[name]??={}
  for(const side of [0,1]){
   const team=j.a===1?side:1-side
   let base
   for(const mode of split==='confirm'?['normal','visible']:['normal','save','stage']){
    const {observe,out}=observer(team)
    const match=game({...j,observe,crossing:mode==='visible'?undefined:null,
      orderPolicy:['normal','visible'].includes(mode)?null:(w,cmd)=>timing(w,cmd,team,mode)},side)
    assert.ok(match.winner>=0)
    const stats=rows[mode]??={games:0,kaelFirst:0,lead:0,wins:0,gained:0,lost:0,progress:0}
    const won=match.winner===team
    if(mode==='normal')base=won
    stats.games++
    stats.kaelFirst+=Number(out.first.some(p=>p.ours&&p.hero==='Kael'))
    stats.lead+=Number(match.first===team)
    stats.wins+=Number(won)
    stats.gained+=Number(!base&&won)
    stats.lost+=Number(base&&!won)
    stats.progress+=out.gain[0]-out.gain[1]
   }
  }
 }
 for(const rows of Object.values(result))for(const stat of Object.values(rows))
  stat.progress=+(stat.progress/stat.games).toFixed(2)
 return result
}
if(require.main===module)console.log(JSON.stringify(compare(process.argv[2]),null,2))
module.exports={timing}
