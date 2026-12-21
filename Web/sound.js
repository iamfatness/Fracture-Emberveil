// Original synthesized cast cues. Frequencies, envelopes, air and transients are
// generated in memory. Reuse one mono buffer per hero and pan each occurrence.
let mixBus,castBuffers
const voices=[
 // length, air attack, release, low/high cutoff, air level, resonant layers
 // Each layer specifies delay, start and end Hz, decay seconds and amplitude.
 [.55,.064,.16,330,2600,.52,[[0,165,42,.16,.63],[.04,597,538,.19,.14],[.055,890,840,.15,.09]]],
 [.18,.003,.045,1600,9300,.63,[[0,322,55,.043,.54],[.006,1160,380,.024,.23],[.016,480,82,.038,.16]]],
 [.39,.015,.086,750,4200,.33,[[0,629,658,.092,.43],[.032,967,988,.12,.28],[.055,1320,1318,.073,.11]]],
 [.57,.032,.105,120,1560,.91,[[.018,137,35,.148,.68],[.038,261,63,.081,.26],[.079,68,31,.14,.39]]],
 [.21,.009,.052,1400,7200,.39,[[0,1920,319,.049,.26],[.012,420,112,.054,.41],[.043,1540,563,.045,.17]]],
 [.35,.036,.085,530,3800,.69,[[0,383,392,.083,.3],[.047,571,586,.098,.22],[.095,760,784,.063,.12]]],
 [.48,.006,.090,2950,10500,.39,[[0,190,78,.093,.39],[.008,1567,1491,.138,.14],[.023,2217,2120,.108,.12],[.044,3371,3346,.078,.073]]],
 [.38,.025,.095,580,4450,.66,[[0,340,67,.086,.64],[.038,1289,1040,.094,.16],[.057,737,645,.118,.19]]],
 [.50,.032,.129,520,2900,.33,[[0,348,329,.121,.42],[.037,652,659,.158,.21],[.078,988,985,.13,.19],[.097,1479,1480,.092,.08]]]
]
function makeCast(ctx,h){
 const [duration,attack,release,lo,hi,air,layers]=voices[h],rate=ctx.sampleRate
 const buffer=ctx.createBuffer(1,Math.ceil(duration*rate),rate),samples=buffer.getChannelData(0)
 let seed=0x2468ace+h,slow=0,fast=0,peak=0
 const high=1-Math.exp(-2*Math.PI*hi/rate),low=1-Math.exp(-2*Math.PI*lo/rate)
 const phases=layers.map(()=>0)
 for(let i=0;i<samples.length;i++){
  const t=i/rate
  seed=(Math.imul(seed,1664525)+1013904223)>>>0
  const noise=seed/2147483648-1
  slow+=low*(noise-slow);fast+=high*(noise-fast)
  let sample=air*(fast-slow)*Math.min(t/attack,1)*Math.exp(-Math.max(0,t-attack)/release)
  for(let j=0;j<layers.length;j++){
   const [at,start,end,decay,volume]=layers[j],u=t-at
   if(u<0)continue
   phases[j]+=2*Math.PI*(end+(start-end)*Math.exp(-3*u/decay))/rate
   sample+=Math.sin(phases[j])*volume*Math.min(1,u/.003)*Math.exp(-u/decay)
  }
  samples[i]=sample*Math.min(1,(duration-t)/.025)
  peak=Math.max(peak,Math.abs(samples[i]))
 }
 for(let i=0;i<samples.length;i++)samples[i]*=.29/peak
 return buffer
}
function prepareSound(ctx){
 if(mixBus?.context===ctx)return
 mixBus=ctx.createGain()
 mixBus.gain.value=muted?0:.85
 const compressor=ctx.createDynamicsCompressor()
 compressor.threshold.value=-10;compressor.knee.value=8;compressor.ratio.value=8
 compressor.attack.value=.002;compressor.release.value=.16
 mixBus.connect(compressor).connect(ctx.destination)
 castBuffers=voices.map((_,h)=>makeCast(ctx,h))
}
function toggleSound(){
 muted=!muted
 if(mixBus)mixBus.gain.setTargetAtTime(muted?0:.85,audioCtx.currentTime,.008)
 if(muted)window.speechSynthesis?.cancel()
}
function castSound(h,v=1,pan=0){
 if(!audioCtx||muted||!mixBus)return
 const source=audioCtx.createBufferSource(),level=audioCtx.createGain(),position=audioCtx.createStereoPanner()
 source.buffer=castBuffers[h]
 position.pan.value=Math.max(-1,Math.min(1,pan))
 level.gain.value=v
 source.connect(level).connect(position).connect(mixBus)
 source.start()
}

// Reuse each hero's tonal center across their kit. E travels upward, R is a
// short descending pair and X has a longer team-relative warning and release.
const roots=[175,494,392,131,311,440,196,233,329]
function abilitySound(h,key,gain,pan,enemy=false){
 const f=roots[h]
 if(key==='E'){
  note(f,f*1.5,.22,.1*gain,'triangle',pan)
  note(f*1.5,f*2,.2,.07*gain,'sine',pan,.065)
  if([1,3,4].includes(h))note(f*3,f*.45,.18,.1*gain,'triangle',pan)
 }else if(key==='R'){
  note(f*2.5,f*1.25,.095,.09*gain,'sine',pan)
  note(f*1.5,f*.75,.18,.08*gain,'triangle',pan,.12)
 }else if(key==='wind'){
  note(f,enemy?f*.45:f*2,.44,.16*gain,'triangle',pan)
  note(f*2,f,.29,.105*gain,'sine',pan,.18)
 }else if(key==='X'){
  note(f*.5,f,.32,.12*gain,'triangle',pan)
  note(f*2,f*2,.45,.06*gain,'sine',pan,.035)
 }
}
const signals={
 empty:[294,220],hold:[330,494],lost:[247,165],tie:[294,311,294],
 edge:[392,494,587],behind:[330,247,196],victory:[392,494,587,784],defeat:[330,294,220,165]
}
function ringSound(key){
 signals[key].forEach((hz,i)=>note(hz,hz,.23,.082,'sine',0,i*.11))
}
function courtSound(w,p,s,now){
 const a=w.count[p.team],b=w.count[1-p.team]
 const state=a===b?(a?'tie':'empty'):a>b?(b?'edge':'hold'):(a?'behind':'lost')
 // Debounce contested edges so a player dancing on the rim cannot spam tones.
 if(state!==s.candidate){s.candidate=state;s.changed=now}
 if(state!==s.announced&&now-s.changed>160&&now-(s.bell??-Infinity)>900){
  if(s.announced||state!=='empty'){ringSound(state);s.bell=now}
  s.announced=state
 }
 if(p.dead||now<(s.nextLandmark??0))return
 s.nextLandmark=now+300
 const mark=landmarks(w.forge,w.n)[p.y<0?0:1],d=dist(mark,p)
 if(d>8)return
 const side=Math.sin(Math.atan2(mark.y-p.y,mark.x-p.x)-angle)
 const v=.035*(1-d/9)*(sight(p,mark)?1:.32),f=mark.tone
 note(f,w.forge?f*.67:f,.95,v,w.forge?'triangle':'sine',side)
 note(f*1.5,f*1.5,.6,v*.65,'sine',side,.17)
 s.nextLandmark=now+(w.forge?2450:3200)
}
