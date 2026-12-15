// Local, sampled tactical replay. Never persist a room URL or access key.
let tape=null,playing=0
function capture(w){
 if(!tape)tape={version:'0.12',map:w.forge?'Foundry Steps':'Basalt Court',forge:w.forge,n:w.n,plans:w.plans,frames:[]}
 const a=tape.frames,last=a[a.length-1]
 if(last&&w.tick-last.tick<12&&w.win<0)return
 a.push({tick:w.tick,time:+w.time.toFixed(2),score:w.score.map(Math.floor),zone:w.zone,
 players:w.players.map(p=>({h:p.h,t:p.team,x:+p.x.toFixed(2),y:+p.y.toFixed(2),hp:Math.ceil(p.hp),dead:!!p.dead,ko:p.kills,heal:Math.floor(p.heal),r:p.alts,xCasts:p.ults,ult:p.ult>0,human:!!p.human}))})
 $('#review').hidden=false
}
function showMoment(){
 const i=+$('#seek').value,f=tape.frames[i],g=$('#mapView').getContext('2d')
 g.fillStyle='#0a1627';g.fillRect(0,0,900,460)
 g.save();g.translate(319,230);g.scale(24,24)
 g.fillStyle='#203247';g.fillRect(-12,-9,24,18)
 g.fillStyle='#705335'
 for(const [x,y,w,d] of terraces(tape.forge))g.fillRect(x-w/2,y-d/2,w,d)
 g.fillStyle='#516279'
 for(const [x,y,u,v] of tape.forge?foundry:basalt)g.fillRect(x,y,u-x,v-y)
 g.beginPath();g.arc(0,0,2.6,0,Math.PI*2);g.strokeStyle=['#edd699','#54e5ff','#ff8779','#fff'][f.zone];g.lineWidth=.09;g.stroke()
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
   const x=319+p.x*24,z=230+p.y*24
   g.beginPath();g.arc(x,z,10,0,Math.PI*2);g.fill()
   if(p.ult){g.strokeStyle='#ffda78';g.lineWidth=3;g.stroke()}
   g.fillStyle='#09111b';g.fillText(j+1+'',x-4,z+5)
  })
 }
 $('#clock').textContent=tape.map+'   /   '+f.time.toFixed(1)+'s   /   '+tape.frames.at(-1).time.toFixed(1)+'s'
}
function stopReplay(){clearTimeout(playing);playing=0;$('#playback').textContent='Play'}
$('#review').onclick=()=>{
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
