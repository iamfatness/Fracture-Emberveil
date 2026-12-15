const get=id=>document.getElementById(id)
let statsLab,orders,acc=0,roundTick=0
const guides=[
 ['Call the entry when Tala has Surge.','Cross to the far edge and disrupt Sera. Save Veil for the return.','Surge through a side lane onto Sera. Leave before your support loses sight.','Keep a safe angle on the diver and save Sanctuary for the retreat.'],
 ['Force a fight inside the ring.','Hold a corner until they commit. Sweep grouped targets.','Stay near Vael and punish anyone entering the ring.','Keep Vael in range. Time Sanctuary after the first burst.'],
 ['Open two sightlines while Vael contests.','Stay on the near edge with a clear path to Sera.','Hold a crossfire. Save Surge for the diver and avoid tunnel vision.','Hold a second angle and keep Vael alive from outside the ring.']
]
function brief(){
 const d=guides[+get('ours').value]
 get('plan').textContent=d[0]+'  •  '+({3:'1 Tank · 1 DPS · 1 Healer',5:'1 Tank · 2 DPS · 2 Healers',6:'2 Tanks · 2 DPS · 2 Healers'})[size.value]
 document.querySelectorAll('.hero').forEach((b,i)=>{
  let job=b.querySelector('span')||b.appendChild(document.createElement('span'))
  job.textContent=d[i+1]
 })
}
for(const k of ['ours','foes'])get(k).innerHTML=tactics.map((t,i)=>'<option value="'+i+'">'+t+'</option>').join('')
size.value='5';get('foes').value='2'
size.onchange=get('ours').onchange=brief;brief()
function beginLab(h){
 w=match(+size.value,arena.value==='forge')
 const side=+get('side').value
 id=w.players.findIndex(p=>p.h===h&&p.team===side)
 for(const p of w.players)p.human=true
 angle=side*Math.PI;roundTick=0;acc=0;orders=null
 const own=+get('ours').value,foe=+get('foes').value
 statsLab={map:arena.value,size:w.n,hero:heroes[h][0],side,rules:get('rule').value,seed:17,spread:+get("spread").value,
  plans:side?[foe,own]:[own,foe],ours:tactics[own],theirs:tactics[foe],deaths:0,contested:0,onPoint:0,flips:0,owner:-1}
 showStats=true;frameTimes=[];nextStats=0
 menu.hidden=true
}
function playLab(m,dt){
 acc+=dt
 const s=statsLab,tick=s.rules==='trial'?fairStep:step
 while(acc+1e-9>=1/60&&w.win<0){
  if(roundTick%6===0)orders=decide(w,s.plans,s.seed,roundTick/6,ray,heroes,s.spread)
  orders[id]=m
  tick(w,orders,1/60);roundTick++;acc-=1/60
  const p=w.players[id]
  if(p.dead&&!s.dead)s.deaths++
  s.dead=!!p.dead
  if(!p.dead&&Math.hypot(p.x,p.y)<2.6)s.onPoint++
  if(w.zone===3)s.contested++
  if(w.zone===1||w.zone===2){
   if(s.owner>=0&&s.owner!==w.zone-1)s.flips++
   s.owner=w.zone-1
  }
  fireTap=jumpTap=abilityTap=false
  m.fire=!!keys.Mouse||!!keys.KeyF;m.skill=!!keys.KeyE;m.jump=!!keys.Space
 }
}
function reviewLab(){
 const s=statsLab,p=w.players[id]
 menu.hidden=false;document.exitPointerLock()
 const result=w.win<0?'Stopped early':w.win===s.side?'Victory':'Defeat'
 Object.assign(s,{result,score:[Math.floor(w.score[s.side]),Math.floor(w.score[1-s.side])],seconds:Math.round(w.time),kills:p.kills,healed:Math.round(p.heal),onPoint:Math.round(s.onPoint/60),contested:Math.round(s.contested/60)})
 get('result').textContent=result+'  ·  '+s.score.join(' – ')+'  ·  '+s.ours+' vs '+s.theirs
 get('numbers').textContent=s.seconds+'s played  ·  '+s.onPoint+'s on point  ·  '+s.contested+'s contested  ·  '+s.flips+' control changes  ·  '+s.deaths+' deaths  ·  '+s.healed+' healed'
 get('notes').value='';get('clarity').value='';get('again').value=''
 get('review').showModal()
}
get('export').onclick=()=>{
 const report={...statsLab,clarity:get('clarity').value,rematch:get('again').value,notes:get('notes').value}
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(report,null,2)],{type:'application/json'}))
 a.download='Fracture-'+Date.now()+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)
}
get('back').onclick=()=>get('review').close()
get('swap').onclick=()=>{get('side').value=String(1-statsLab.side);get('review').close();start(w.players[id].h)}
