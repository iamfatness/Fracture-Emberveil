// Local, sampled tactical replay. Never persist a room URL or access key.
let tape=null,playing=0
function capture(w,force=false){
 if(!tape)tape={version:'0.13',online,localSlot:id,radius:w.radius,map:w.forge?'Foundry Steps':'Basalt Court',forge:w.forge,n:w.n,plans:w.plans,frames:[]}
 const a=tape.frames,last=a[a.length-1]
 if(last&&(w.tick===last.tick||(!force&&w.tick-last.tick<12&&w.win<0)))return
 a.push({tick:w.tick,time:+w.time.toFixed(2),score:w.score.map(Math.floor),zone:w.zone,count:w.count,
 players:w.players.map(p=>({h:p.h,t:p.team,high:floorAt(w.forge,p.x,p.y)>.4,wind:p.wind>0,recap:p.recap||undefined,x:+p.x.toFixed(2),y:+p.y.toFixed(2),hp:Math.ceil(p.hp),dead:!!p.dead,ko:p.kills,heal:Math.floor(p.heal),r:p.alts,xCasts:p.ults,ult:p.ult>0,human:!!p.human}))})
 tape.teams=[0,1].map(team=>{
  const roster=w.players.filter(p=>p.team===team)
  return {heroes:roster.map(p=>heroes[p.h][0]),healing:Math.round(roster.reduce((sum,p)=>sum+p.heal,0))}
 })
 tape.objective={contestedSeconds:w.contestedTicks/60,tiedSeconds:w.tiedTicks/60,majoritySeconds:(w.contestedTicks-w.tiedTicks)/60}
 $('#review').hidden=false
}
function showMoment(){
 const i=+$('#seek').value,f=tape.frames[i],g=$('#mapView').getContext('2d')
 g.fillStyle='#0a1627';g.fillRect(0,0,900,460)
 g.save();g.translate(319,230);g.scale(16,16)
 g.fillStyle='#203247';g.fillRect(-18,-13,36,26)
 g.fillStyle='#705335'
 for(const [x,y,w,d] of terraces(tape.forge))g.fillRect(x-w/2,y-d/2,w,d)
 g.fillStyle='#516279'
 for(const [x,y,u,v] of tape.forge?foundry:basalt)g.fillRect(x,y,u-x,v-y)
 g.beginPath();g.arc(0,0,tape.radius,0,Math.PI*2);g.strokeStyle=['#edd699','#54e5ff','#ff8779','#fff'][f.zone];g.lineWidth=.09;g.stroke()
 g.restore()
 const colors=['#59e7ff','#ff9586']
 g.font='bold 14px Arial'
 for(let t=0;t<2;t++){
  const y=24+221*t
  g.fillStyle=colors[t];g.fillText((t?'EAST':'WEST')+'   '+f.score[t]+'%      KO    Heal   R    X',646,y)
  f.players.filter(p=>p.t===t).forEach((p,j)=>{
   const b=y+27+j*30
   g.fillStyle=p.dead?'#8393a9':colors[t]
   g.fillText((j+1)+'  '+heroes[p.h][0],646,b)
   for(const [v,x] of [[p.ko,760],[p.heal,796],[p.r,845],[p.xCasts,877]])g.fillText(v+'',x,b)
   if(p.dead)return
   g.fillRect(646,b+4,88*p.hp/heroes[p.h][4],3)
   const x=319+p.x*16,z=230+p.y*16
   g.beginPath();g.arc(x,z,10,0,Math.PI*2);g.fill()
   if(p.ult){g.strokeStyle='#ffda78';g.lineWidth=3;g.stroke()}
   g.fillStyle='#09111b';g.fillText(j+1+'',x-4,z+5)
  })
 }
 $('#clock').textContent=tape.map+'   /   '+f.time.toFixed(1)+'s   /   '+tape.frames.at(-1).time.toFixed(1)+'s'
}
function stopReplay(){clearTimeout(playing);playing=0;$('#playback').textContent='Play'}
function analyze(tape){
 const deaths=[],rets=[],runs=[]
 let on=0,high=0,play=0,wait=0,fallen=null,spawn=null,prior=null
 for(const f of tape.frames){
  const p=f.players[tape.localSlot]
  const dt=prior?f.time-prior.time:0
  if(prior){
   const q=prior.players[tape.localSlot]
   if(q.dead)wait+=dt
   else{
    play+=dt
    if(Math.hypot(q.x,q.y)<tape.radius)on+=dt
    if(q.high)high+=dt
   }
   if(p.dead&&!q.dead){fallen=f.time;spawn=null;deaths.push({time:f.time,recap:p.recap})}
   if(!p.dead&&q.dead)spawn=f.time
  }
  if(!p.dead&&spawn!==null&&Math.hypot(p.x,p.y)<tape.radius){
   runs.push(f.time-spawn)
   if(fallen!==null)rets.push(f.time-fallen)
   fallen=spawn=null
  }
  prior=f
 }
 const avg=a=>a.length?+(a.reduce((x,y)=>x+y,0)/a.length).toFixed(2):null
 return {deaths,completedReturns:rets.length,meanDeathToRing:avg(rets),meanRun:avg(runs),secondsAlive:+play.toFixed(1),secondsDead:+wait.toFixed(1),secondsOnPoint:+on.toFixed(1),secondsHigh:+high.toFixed(1)}
}
$('#review').onclick=()=>{
 const s=tape.localSummary=analyze(tape)
 $('#roundStats').textContent='You   /   '+s.secondsOnPoint+'s on point   ·   '+s.secondsHigh+'s elevated   ·   '+s.secondsDead+'s dead   ·   '+(s.completedReturns?s.meanDeathToRing+'s mean return  ('+s.meanRun+'s travel)':'No completed return')
 const teams=tape.teams
 tape.network=tape.online?link.report():null
 const o=tape.objective,ack=tape.network?.inputAckMs
 $('#matchStats').textContent=o.contestedSeconds.toFixed(1)+'s contested ('+o.tiedSeconds.toFixed(1)+'s tied) · West / East healing '+teams[0].healing+' / '+teams[1].healing+
  (ack?' · Input ack p50 / p95 '+Math.round(ack.p50)+' / '+Math.round(ack.p95)+' ms':'')
 $('#seek').max=tape.frames.length-1;$('#seek').value=0
 $('#analysis').showModal();showMoment()
}
$('#analysis').onclose=stopReplay
$('#seek').oninput=()=>{stopReplay();showMoment()}
$('#playback').onclick=()=>{
 if(playing)return stopReplay()
 const seek=$('#seek')
 if(seek.value===seek.max)seek.value=0
 $('#playback').textContent='Pause'
 function advance(){
  showMoment()
  const i=+seek.value
  if(i>=+seek.max)return stopReplay()
  playing=setTimeout(()=>{seek.value=i+1;advance()},(tape.frames[i+1].time-tape.frames[i].time)*1000)
 }
 advance()
}
$('#saveTrace').onclick=()=>{
 const a=document.createElement('a')
 a.href=URL.createObjectURL(new Blob([JSON.stringify(tape)],{type:'application/json'}))
 a.download='Fracture-'+Date.now()+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000)
}
