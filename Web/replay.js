// Local, sampled tactical replay. Never persist a room URL or access key.
let tape=null,playing=0
// Only aggregate metrics go into a trace. Never serialize socket messages.
function playtestNetwork(){
 const acks=[],gaps=[],corrections=[]
 let lastEcho=0,lastArrival=null
 function summarize(values){
  if(!values.length)return null
  const sorted=values.slice().sort((a,b)=>a-b)
  const at=p=>+sorted[Math.ceil(sorted.length*p)-1].toFixed(3)
  return {samples:sorted.length,p50:at(.5),p95:at(.95),max:at(1)}
 }
 return {
  receive(echo,now,correction){
   if(lastArrival!==null)gaps.push(now-lastArrival)
   lastArrival=now
   if(echo>lastEcho&&echo<=now){
    lastEcho=echo
    acks.push(now-echo)
    ackMs=Math.round(now-echo)
   }
   if(Number.isFinite(correction))corrections.push(correction)
  },
  report(){
   return {inputAckMs:summarize(acks),snapshotGapMs:summarize(gaps),correctionMeters:summarize(corrections)}
  }
 }
}
let playtest
function capture(w,force=false){
 if(!tape){
  if(online)ackMs=0 // Ignore the previous connection until the first fresh echo.
  tape={online,version:'0.14-dev',localSlot:id,radius:w.radius,map:w.forge?'Foundry Steps':'Basalt Court',forge:w.forge,n:w.n,plans:w.plans,frames:[]}
  if(online&&/^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/.test(w.roundId))tape.roundId=w.roundId
 }
 const a=tape.frames,last=a[a.length-1]
 if(last&&(w.tick===last.tick||(!force&&w.tick-last.tick<12&&w.win<0)))return
 a.push({ackMs:tape.online&&ackMs>0?ackMs:undefined,interactions:w.players[id].contact+w.players[id].hurt,tick:w.tick,time:+w.time.toFixed(2),score:w.score.map(Math.floor),zone:w.zone,count:w.count,
 players:w.players.map(p=>({h:p.h,t:p.team,high:floorAt(w.forge,p.x,p.y)>.4,wind:p.wind>0,recap:p.recap||undefined,x:+p.x.toFixed(2),y:+p.y.toFixed(2),hp:Math.ceil(p.hp),dead:!!p.dead,ko:p.kills,heal:Math.floor(p.heal),r:p.alts,xCasts:p.ults,ult:p.ult>0,human:!!p.human}))})
 if(w.players[id].run)tape.contribution={...w.players[id].run}
 const {contestedTicks=0,tiedTicks=0}=w
 tape.objective={contestedSeconds:contestedTicks/60,tiedSeconds:tiedTicks/60,majoritySeconds:(contestedTicks-tiedTicks)/60}
 tape.teams=[0,1].map(team=>{
  const roster=w.players.filter(p=>p.team===team)
  return {heroes:roster.map(p=>heroes[p.h][0]),healing:Math.round(roster.reduce((sum,p)=>sum+p.heal,0))}
 })
 $('#review').hidden=false
}
function fallLine(pos){
 const a=Math.abs(pos.bearing)
 const side=a<15?'Front':a>=165?'Behind':a+'° '+(pos.bearing>0?'right':'left')
 const guard=pos.veil==='bypass'?' · Outside Veil':pos.veil==='held'?' · Veil reduced hit':''
 const lane={clear:'Healer lane open',blocked:'Cover blocked healer sight',down:'No other healer alive',far:'Beyond healing shot range'}
 return 'Final hit   '+side+guard+'   /   '+(pos.onPoint?'On point':'Off point')+'   /   '+lane[pos.lane]
}
// The first observed exchange can be a trade within one sampling interval.
function firstExchange(tape){
 const frames=tape.frames
 for(let i=1;i<frames.length;i++){
  const f=frames[i],before=frames[i-1]
  const fallen=f.players.filter((p,j)=>p.dead&&!before.players[j].dead)
  if(!fallen.length)continue
  let end=i
  while(end+1<frames.length&&frames[end].time<f.time+5)end++
  const last=frames[end],losses=[0,0]
  for(let k=i+1;k<=end;k++)frames[k].players.forEach((p,j)=>{
   if(p.dead&&!frames[k-1].players[j].dead)losses[p.t]++
  })
  return {index:i,end,time:f.time,seconds:+(last.time-f.time).toFixed(2),losses,
   first:fallen.map(p=>({team:p.t,hero:p.h})),gain:last.score.map((n,t)=>n-f.score[t])}
 }
 return null
}
function showMoment(){
 const i=+$('#seek').value,f=tape.frames[i],g=$('#mapView').getContext('2d')
 g.fillStyle='#0a1627';g.fillRect(0,0,900,460)
 const [width,depth]=courtSize(tape.forge,tape.n),scale=Math.min(16,600/width,420/depth)
 g.save();g.translate(319,230);g.scale(scale,scale)
 g.fillStyle='#203247';g.fillRect(-width/2,-depth/2,width,depth)
 g.fillStyle='#705335'
 for(const [x,y,w,d] of terraces(tape.forge,tape.n))g.fillRect(x-w/2,y-d/2,w,d)
 g.fillStyle='#516279'
 for(const [x,y,u,v] of courtBlocks(tape.forge,tape.n))g.fillRect(x,y,u-x,v-y)
 g.beginPath();g.arc(0,0,tape.radius,0,Math.PI*2);g.strokeStyle=['#edd699','#54e5ff','#ff8779','#fff'][f.zone];g.lineWidth=.09;g.stroke()
 g.restore()
 const local=f.players[tape.localSlot],pos=local.dead&&local.recap?.position
 const event=tape.localSummary?.exchange
 const cue=$('#reviewCue')
 cue.textContent=pos?fallLine(pos):''
 if(event&&i>=event.index&&i<=event.end){
  const fallen=event.first.map(p=>(p.team?'East ':'West ')+heroes[p.hero][0]).join(' + ')
  const gain=f.score.map((score,t)=>score-tape.frames[event.index].score[t])
  cue.textContent='Fell first   '+fallen+'    /    Point gain   West +'+gain[0]+'   East +'+gain[1]
   +(pos?'    ·    '+fallLine(pos):'')
 }
 // Show the recorded fall position. Never track a live opponent after the hit.
 if(pos){
  const x=319+local.x*scale,y=230+local.y*scale
  g.save()
  g.translate(x,y)
  g.beginPath();g.arc(0,0,11,0,Math.PI*2)
  g.fillStyle='#201721';g.fill()
  g.strokeStyle='#ffdc98';g.lineWidth=2;g.stroke()
  g.beginPath();g.moveTo(-4,-4);g.lineTo(4,4);g.moveTo(-4,4);g.lineTo(4,-4);g.stroke()
  g.restore()
 }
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
   const x=319+p.x*scale,z=230+p.y*scale
   g.beginPath();g.arc(x,z,10,0,Math.PI*2);g.fill()
   if(p.ult){g.strokeStyle='#ffda78';g.lineWidth=3;g.stroke()}
   g.fillStyle='#09111b';g.fillText(j+1+'',x-4,z+5)
  })
 }
 $('#clock').textContent=tape.map+'   /   '+f.time.toFixed(1)+'s   /   '+tape.frames.at(-1).time.toFixed(1)+'s'
}
function stopReplay(){clearTimeout(playing);playing=0;$('#playback').textContent='Play'}
function analyze(tape){
 const deaths=[],rets=[],runs=[],fights=[],waits=[],acks=[]
 const avg=a=>a.length?+(a.reduce((x,y)=>x+y,0)/a.length).toFixed(2):null
 const seconds=(end,start)=>+(end-start).toFixed(2)
 let on=0,high=0,play=0,wait=0,current=null,prior=null
 for(const [index,f] of tape.frames.entries()){
  const p=f.players[tape.localSlot]
  if(f.ackMs>0)acks.push(f.ackMs)
  if(prior){
   const q=prior.players[tape.localSlot],dt=f.time-prior.time
   if(q.dead)wait+=dt
   else{
    play+=dt
    if(Math.hypot(q.x,q.y)<tape.radius)on+=dt
    if(q.high)high+=dt
   }
   if(current && !q.dead && f.interactions>prior.interactions && current.contact==null){
    current.contact=seconds(f.time,current.time)
    fights.push(current.contact)
   }
   if(p.dead&&!q.dead){
    if(current?.status==='pending')current.status='eliminated'
    current={index,time:f.time,recap:p.recap,status:'pending'}
    deaths.push(current)
   }
   if(current && !p.dead&&q.dead){
    current.respawn=f.time
    waits.push(seconds(f.time,current.time))
   }
   if(current?.status==='pending' && !p.dead && Math.hypot(p.x,p.y)<tape.radius){
    current.status='returned'
    current.returnSeconds=seconds(f.time,current.time)
    rets.push(current.returnSeconds)
    runs.push(seconds(f.time,current.respawn))
   }
  }
  prior=f
 }
 acks.sort((a,b)=>a-b)
 const completed=Math.max(...prior.score)>=100
 if(current?.status==='pending')current.status=completed?'round ended':'recording ended'
 const local=prior.players[tape.localSlot]
 return {deaths,completed,exchange:firstExchange(tape),team:local.t,hero:local.h,completedReturns:rets.length,
  missedReturns:deaths.filter(d=>d.status==='eliminated').length,
  censoredReturns:deaths.filter(d=>d.status.endsWith('ended')).length,
  ackSamples:acks.length,ackP90Ms:acks[Math.ceil(.9*acks.length)-1]??null,
  meanDeathToContact:avg(fights),meanRespawn:avg(waits),meanDeathToRing:avg(rets),meanRun:avg(runs),
  secondsAlive:+play.toFixed(1),secondsDead:+wait.toFixed(1),secondsOnPoint:+on.toFixed(1),secondsHigh:+high.toFixed(1)}
}
$('#review').onclick=()=>{
 const s=tape.localSummary=analyze(tape),panel=$('#roundStats')
 const matchup=tape.plans.map(i=>comps[i]).join(' vs ')
 const metrics=[heroes[s.hero][0]+' · '+(s.team?'East':'West'),matchup,s.secondsOnPoint+'s on point',s.secondsHigh+'s elevated',s.secondsDead+'s dead']
 if(s.ackSamples)metrics.push('ACK p90 '+s.ackP90Ms+' ms')
 tape.network=tape.online?playtest.report():null
 const o=tape.objective,ack=tape.network?.inputAckMs
 metrics.push(o.contestedSeconds.toFixed(1)+'s contested ('+o.tiedSeconds.toFixed(1)+'s tied)',
  'West / East healing '+tape.teams.map(t=>t.healing).join(' / '))
 if(ack)metrics.push('ACK p50 / p95 '+Math.round(ack.p50)+' / '+Math.round(ack.p95)+' ms')
 $('#contribution').textContent=tape.contribution?contributionText(s.hero,tape.contribution):''
 panel.textContent=metrics.join('   /   ')
 if(s.deaths.length){
  const jump=document.createElement('select')
  jump.setAttribute('aria-label','Review an elimination')
  jump.add(new Option('Review deaths ('+s.deaths.length+')',''))
  for(const d of s.deaths){
   const result=d.status==='returned'?d.returnSeconds+'s to point':d.status==='eliminated'?'died before return':d.status
   const by=d.recap?' · '+heroes[d.recap.killer][0]:''
   jump.add(new Option(d.time+'s'+by+' · '+result,d.index))
  }
  jump.onchange=()=>{
   if(!jump.value)return
   stopReplay()
   let i=+jump.value
   const target=tape.frames[i].time-2
   while(i>0&&tape.frames[i].time>target)i--
   $('#seek').value=i
   showMoment()
   jump.value=''
  }
  panel.append(document.createElement('br'),jump,'  '+s.completedReturns+' returned · '+s.missedReturns+' died en route · '+s.censoredReturns+' cut short')
  if(s.completedReturns)panel.append(' · '+s.meanDeathToRing+'s mean return')
  if(s.meanDeathToContact!=null)panel.append(' · '+s.meanDeathToContact+'s to contact')
 }
 const exchange=$('#exchange')
 exchange.hidden=!s.exchange
 exchange.onclick=()=>{
  stopReplay()
  $('#seek').value=s.exchange.index
  showMoment()
  if(s.exchange.end>s.exchange.index)playUntil(s.exchange.end)
 }
 $('#seek').max=tape.frames.length-1;$('#seek').value=0
 $('#analysis').showModal();showMoment()
}
$('#analysis').onclose=stopReplay
$('#seek').oninput=()=>{stopReplay();showMoment()}
$('#playback').onclick=()=>{
 if(playing)return stopReplay()
 playUntil(+$('#seek').max)
}
function playUntil(end){
 const seek=$('#seek')
 if(seek.value===seek.max)seek.value=0
 $('#playback').textContent='Pause'
 function advance(){
  showMoment()
  const i=+seek.value
  if(i>=end)return stopReplay()
  playing=setTimeout(()=>{seek.value=i+1;advance()},(tape.frames[i+1].time-tape.frames[i].time)*1000)
 }
 advance()
}
$('#saveTrace').onclick=()=>{
 const a=document.createElement('a')
 a.href=URL.createObjectURL(new Blob([JSON.stringify(tape)],{type:'application/json'}))
 a.download='Fracture-'+Date.now()+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000)
}
