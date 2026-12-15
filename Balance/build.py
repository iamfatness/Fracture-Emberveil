from pathlib import Path
here=Path(__file__).resolve().parent
text=(here.parent/'Forge/build/Emberveil-Competitive-v009.html').read_text()
def patch(old,new):
 global text
 assert text.count(old)==1,old
 text=text.replace(old,new)
patch('</style><canvas','''body,select,button{font-family:Arial,sans-serif}select{font:15px Arial,sans-serif;height:auto;line-height:normal;padding:9px 14px}main{padding:3vh 5vw;background-color:#07142260}h1{font-size:clamp(28px,5vw,62px)}
main p{margin:.65em 0}.hero span{display:block;min-height:66px;margin:9px 11px 0;line-height:1.4;color:#d1ddef}
.hero img{height:clamp(72px,14vh,155px)}button.hero{margin:1vh 12px 1vh 0}
#strategy{display:flex;gap:12px;flex-wrap:wrap;margin:12px 0}
#strategy label{display:grid;gap:5px;color:#ffe2a2;font-size:13px}
#review{max-width:min(88vw,660px);color:#feebc7;background:#0d1a2e;border:1px solid #d1a358}
#review::backdrop{background:#070e1fcc}#review textarea{width:98%;margin:15px 0;background:#182941;color:white;padding:6px;font:inherit}
#review button{margin:5px}#review label{display:block;margin:8px}#mode{display:none}
</style><canvas''')
patch('<small>EMBERVEIL</small>','<small>EMBERVEIL / SCRIM LAB</small>')
patch('<select id=arena','''<div id=strategy><label>Your team<select id=ours></select></label><label>Rivals<select id=foes></select></label>
<label>Spawn<select id=side><option value=0>West</option><option value=1>East</option></select></label>
<label>Rules<select id=rule><option value=baseline>0.09</option><option value=trial>Same-tick trial</option></select></label><label>Bot aim variation<select id=spread><option value=1>Standard</option><option value=2>Double</option></select></label></div>
<select id=arena''')
patch('<div id=choices>', '<p id=plan></p><div id=choices>')
patch('Solo with bots · Choose a hero','Solo practice · Fixed heroes · Select a role to start · Q ends the drill and opens your review')
patch('<dialog id=portrait','''<dialog id=review><small>MATCH REVIEW</small><h2 id=result></h2><p id=numbers></p>
<label>Could you identify a counter? <select id=clarity><option value="">Choose</option><option>Yes</option><option>No</option><option>Unsure</option></select></label>
<label>Want another round? <select id=again><option value="">Choose</option><option>Yes</option><option>No</option></select></label>
<textarea id=notes rows=3 placeholder="Which decision helped or hurt? What could your opponent have done?"></textarea>
<button id=export>Save review</button><button id=swap>Replay other side</button><button id=back>Setup</button><p>Saving downloads a JSON file on your device. No feedback is transmitted.</p></dialog>
<dialog id=portrait''')
patch('function start(i){','\n'.join((here/name).read_text() for name in ('candidate.js','plans.js','lab.js'))+'\nfunction start(i){')
patch('w=match(+size.value,arena.value==="forge");id=join(w,i);angle=0;menu.hidden=true','beginLab(i)')
patch('if(!menu.hidden)return\n if(!e.repeat){','if(!menu.hidden)return\n if(e.code==="KeyQ"){reviewLab();return}\n if(!e.repeat){')
patch('step(w,{[id]:m},dt);fireTap=jumpTap=abilityTap=false','playLab(m,dt)')
patch('if(!online&&w.win>=0)end()', 'if(!online&&(w.win>=0||w.time>=720))reviewLab()')
patch('performanceHUD(now,elapsed);','''performanceHUD(now,elapsed);g.save();g.font="bold 14px system-ui";g.fillStyle="#fce4b8";g.textAlign="right";g.fillText(statsLab.ours+" vs "+statsLab.theirs+"   /   Q  Review",1250,36);g.restore();''')
(here.parents[1]/'Emberveil-Scrim-Lab.html').write_text(text)
