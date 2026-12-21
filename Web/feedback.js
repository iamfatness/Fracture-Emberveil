// Rasterize each static vignette once. Rebuilding full-screen gradients during
// first contact and first guard caused long stalls on the Windows Chrome path.
const edges=new Map()
function edgeTint(color,inner,outer,opacity){
 const key=color+'/'+inner+'/'+outer
 let mask=edges.get(key)
 if(!mask){
  mask=document.createElement('canvas')
  mask.width=640;mask.height=360
  // Request software rasterization only for the small, immutable mask.
  const ctx=mask.getContext('2d',{willReadFrequently:true})
  const ramp=ctx.createRadialGradient(320,180,inner/2,320,180,outer/2)
  ramp.addColorStop(0,color+'00');ramp.addColorStop(1,color)
  ctx.fillStyle=ramp;ctx.fillRect(0,0,640,360)
  edges.set(key,mask)
 }
 g.save();g.globalAlpha*=opacity;g.shadowBlur=0
 g.drawImage(mask,0,0,1280,720)
 g.restore()
}
const calls=['Stand in my dawn','Burn past the veil','Rise with the day','Split the court','Follow my shadow','One more breath','Silence in snow','Feed the forge','I bind the stars']
let speechAt=-Infinity
function callout(q,enemy,now){
 if(muted||!window.speechSynthesis||!window.SpeechSynthesisUtterance||now-speechAt<1700)return
 const voice=new SpeechSynthesisUtterance((enemy?'Enemy ':'')+calls[q.h])
 voice.lang='en-US';voice.volume=.58;voice.rate=1.17
 voice.pitch=[.74,1.24,1.13,.57,.94,1.34,.66,1.05,.81][q.h]
 try{speechSynthesis.speak(voice);speechAt=now}catch{}
}
function heard(q,last,p,now,self){
 if(q.dead||!last||last.h!==q.h)return
 const d=dist(q,p)
 if(d>15)return
 const side=self?0:Math.sin(Math.atan2(q.y-p.y,q.x-p.x)-angle)
 const amp=self?1:Math.min(.8,2/(d+1))*(sight(q,p)?1:.42)
 const freq=roots[q.h],enemy=q.team!==p.team
 if(q.wind>last.wind){
  abilitySound(q.h,'wind',amp,side,enemy)
  if(self||enemy)callout(q,enemy,now)
 }
 if(q.ult>last.ult)abilitySound(q.h,'X',amp,side)
 if(q.secondary>last.secondary)abilitySound(q.h,'R',amp,side)
 if(q.active>last.active)abilitySound(q.h,'E',amp,side)
 if(q.blocking&&!last.blocking)note(310,730,.18,.08*amp,'triangle',side)
 if(q.exhausted&&!last.exhausted)note(360,96,.24,.085*amp,'triangle',side)
 if(self&&last.cd>0&&!q.cd&&!last.dead)note(freq*2,freq*3,.095,.044,'sine')
 if(last.dead)return
 if(q.vy>2&&last.vy<=0)note(freq*.65,freq*1.7,.14,.06*amp,'triangle',side)
 if(q.land>last.land+.1)note(freq*.62,32,.2,.15*amp,'triangle',side)
 if(!self&&(!enemy||d>=10))return
 const travel=dist(q,last),steps=feedback.steps
 if(Math.abs(q.vy)>.01||travel>1){steps[q.uid]=0;return}
 steps[q.uid]=(steps[q.uid]||0)+travel
 if(steps[q.uid]>=strides[q.h][1]){
  steps[q.uid]%=strides[q.h][1]
  const gain=(self?.036:.11)*amp
  note(freq*.55,role(q.h)===0?38:66,.105,gain,'triangle',side)
  if(q.lift>.3)note(freq*2.5,freq*2,.13,gain*.72,'sine',side)
 }
}
// Responsive local cues are distinct from server-confirmed contacts.
let audioCtx,muted=false,feedback={},shake=0,localCast=0,nextCast=0
function soundStart(){
 if(!window.AudioContext)return
 audioCtx??=new AudioContext()
 prepareSound(audioCtx)
 audioCtx.resume().catch(()=>{})
}
function note(a,b,d,v,type='sine',pan=0,offset=0){
 if(!audioCtx||muted||audioCtx.state!=='running'&&!audioCtx.startRendering)return
 const ctx=audioCtx,t=ctx.currentTime+offset,o=ctx.createOscillator(),gain=ctx.createGain(),pos=ctx.createStereoPanner()
 o.type=type;o.frequency.setValueAtTime(a,t);o.frequency.exponentialRampToValueAtTime(b,t+d)
 pos.pan.value=Math.max(-1,Math.min(1,pan));gain.gain.setValueAtTime(.0001,t);gain.gain.exponentialRampToValueAtTime(v,t+.009);gain.gain.exponentialRampToValueAtTime(.0001,t+d)
 o.connect(gain).connect(pos).connect(mixBus);o.start(t);o.stop(t+d+.015)
}
/*SOUND*/
// The attack can start immediately. Only the server contact counter can
// check the wrist. Late confirmations never restart a completed animation.
function vaelContact(cast,impact,now){
 const elapsed=now-cast
 if(!cast||!(impact>=cast&&impact-cast<=270)||now<impact||elapsed>=440)return 0
 const start=Math.max(cast+138,impact)
 const age=now-start
 if(age<=0||age>=154)return 0
 const u=Math.min(1,age/48,(154-age)/86)
 return u*u*(3-2*u)
}
function anticipate(p,m,now){
 if(m.fire&&!m.block&&!p.dead&&now>=nextCast){
  localCast=now;nextCast=now+1000*heroes[p.h][7]/(formats[w.n].tempo[p.h]||1)/(p.haste||1)/(p.h===1&&floorAt(w.forge,p.x,p.y)>0?1.15:p.h===7&&p.hp<107.5?1.1:1)/(p.h===7&&p.active?1.3:1);castSound(p.h)
 }
}
function trackCombat(w,id,now){
 const p=w.players[id],s=feedback
 if(s.id!==id||s.time>w.time){feedback={id,time:w.time,old:w.players.map(q=>({...q})),steps:[],events:[]};return}
 s.before=s.time;s.time=w.time
 courtSound(w,p,s,now)
 const prev=s.old[id]
 if(p.counterUntil>w.time&&p.counterUntil!==prev.counterUntil){
  note(392,523,.11,.065,'sine');note(784,1046,.18,.05,'sine',0,.06)
 }
 if(p.counterAt&&p.counterAt!==prev.counterAt)note(112,32,.26,.19,'triangle')
 if(p.pushedAt&&p.pushedAt!==prev.pushedAt)note(240,54,.28,.1,'triangle',Math.sin(p.from-angle))
 if(p.blockHit&&p.blockHit!==prev.blockHit){
  note(490,180,.15,.12,'triangle');note(985,645,.16,.045,'sine')
 }
 if(p.hurt!==prev.hurt){
  s.damage=now;s.from=p.from;s.veil=p.veilHit;shake=s.veil?.006:.015
  note(118,39,.19,.15,'triangle',Math.sin(p.from-angle))
  if(s.veil){note(932,650,.26,.064);note(1398,1040,.19,.04,'sine',0,.02)}
 }
 if(p.land>prev.land+.1)shake=.012
 if(p.contact!==prev.contact){
  let healed=p.amount>0
  s.hit=now;s.heal=healed;s.hitVeil=p.hitVeil
  note(healed?660:1180,healed?990:690,.1,.055)
  if(melee(p.h)&&p.amount<0){
   s.impactAt=now
   note(166,45,.22,.22,'triangle')
   note(76,33,.19,.16,'sine',0,.018)
   note(1620,890,.23,.047,'sine',0,.012)
  }
  const multi=melee(p.h)&&p.sweepCount>1
  // Combine rapid same-type hits into a short, readable burst.
  const prior=s.events.at(-1)
  if(!multi&&prior&&prior.good===healed&&now-prior.start<280&&!prior.multi){
   prior.amount+=Math.abs(p.amount);prior.at=now
   prior.label=(healed?'+':'')+Math.round(prior.amount)
  }else s.events.push({start:now,multi,amount:Math.abs(p.amount),at:now,label:multi?Math.round(p.sweepDamage)+'  /  '+p.sweepCount+' HIT':(healed?'+':'')+Math.round(Math.abs(p.amount)),good:healed})
 }
 if(p.kills>prev.kills){s.ko=now;s.blows=p.kills-prev.kills;note(330,440,.17,.09);note(660,990,.31,.09,'triangle',0,.09)}
 if(p.dead&&!prev.dead)note(280,38,.91,.12,'triangle')
 for(let [i,q] of w.players.entries()){
  let last=s.old[i]
  heard(q,last,p,now,i===id)
  if(i!==id&&last&&q.shot!==last.shot){
   let d=dist(q,p),pan=Math.sin(Math.atan2(q.y-p.y,q.x-p.x)-angle)
   if(d<14)castSound(q.h,(sight(q,p)?.36:.12)/(1+d*.34),pan)
  }
  s.old[i]={...q}
 }
}
function indicators(p,now){
 const s=feedback
 if(!s.events)return
 g.save()
 if(now-s.damage<440&&!p.dead){
  let f=1-(now-s.damage)/440
  edgeTint(s.veil?'#eab14f':'#f21e14',219,710,(s.veil?.32:.65)*f)
  let a=s.from-angle-Math.PI/2;g.strokeStyle=s.veil?'#ffdc82':'#ff584c';g.lineWidth=5;g.beginPath();g.arc(640,360,93,a-.29,a+.29);g.stroke()
 }
 g.shadowColor='#000';g.shadowBlur=4
 if(!p.h&&now-s.impactAt<188){
  const age=Math.max(0,(now-s.impactAt)/188)
  g.save();g.translate(640,360);g.globalAlpha=1-age
  g.strokeStyle='#ffbf49';g.lineWidth=2.4;g.beginPath()
  for(let i=0;i<8;i++){
   const a=i*Math.PI/4+.18,r=20+30*age,d=r+(i%2?13:7)*(1-age)
   g.moveTo(Math.cos(a)*r,Math.sin(a)*r);g.lineTo(Math.cos(a)*d,Math.sin(a)*d)
  }
  g.stroke();g.restore()
 }
 if(now-s.hit<164){
  g.strokeStyle=s.heal?'#70ffcd':s.hitVeil?'#76dfff':'#fff4cd';g.lineWidth=2.6;g.beginPath()
  for(let i of [-1,1])for(let j of [-1,1]){g.moveTo(640+i*7,360+j*7);g.lineTo(640+i*15,360+j*15)}
  g.stroke()
 }
 s.events=s.events.filter(e=>now-e.at<490)
 for(let e of s.events){
  let age=(now-e.at)/490
  g.globalAlpha=1-age*age;text(e.label,672+age*27,340-66*age,18,e.good?'#87ffd8':'#fff6dc')
 }
 g.globalAlpha=1
 if(now-s.ko<1050&&!p.dead)text(s.blows>1?s.blows+' FINAL BLOWS':'FINAL BLOW',640,496,17,gold)
 if(muted)text('MUTED',1206,42,13,whiteInk)
 g.restore()
}
const whiteInk='#faf6ee'
