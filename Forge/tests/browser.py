from playwright.sync_api import sync_playwright
from pathlib import Path
import os
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM') or None,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 p=b.new_page(viewport={'width':1240,'height':800})
 p.add_init_script("Object.defineProperty(Element.prototype,'requestPointerLock',{value:async()=>{},configurable:false})")
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.route('https://**/*',lambda r:r.abort())
 p.goto(Path('build/Emberveil-Forge.html').resolve().as_uri())
 p.wait_for_function('document.querySelector("#status").textContent==="Preview checks passed"')
 p.wait_for_timeout(500);p.screenshot(path='build/Inspector.png')
 for name in ['Walk','Run','Jump','Guard','Sweep','Idle','Pause','Skeleton','Wireframe','Turntable','Front']:
  p.get_by_text(name,exact=True).first.click(timeout=6000)
 p.locator('#file').set_input_files({'name':'bad.glb','mimeType':'model/gltf-binary','buffer':b'bad'})
 p.wait_for_function('document.querySelector("#status").textContent.startsWith("Rejected")')
 p.locator('#file').set_input_files('assets/vael.glb')
 p.wait_for_function('document.querySelector("#name").textContent==="vael.glb"')
 p.goto(Path('build/Forge-Playtest.html').resolve().as_uri())
 p.wait_for_function("typeof court3==='function'")
 p.evaluate("""()=>{w=match(3);id=join(w,1);w.players[id].y=0;w.players[id].x=-4;w.players[0].x=0;w.players[1].x=1;w.players[1].y=1;w.players[1].active=1;draw()}""")
 state=p.evaluate("""()=>{let sk=[];for(let r of pilots.keys())r.traverse(o=>{if(o.isSkinnedMesh&&o.parent.visible)sk.push(o.skeleton.bones[0])});return [pilots.size,[...pilots.values()],new Set(sk).size]}""")
 print('Actors, clips, independent bone roots',state)
 assert state[0]==2 and set(state[1])=={'Idle','Guard'} and state[2]>=2
 p.locator('.hero').nth(1).click()
 p.wait_for_function('menu.hidden && w.time>0.1')
 p.screenshot(path='build/Match.png')
 assert not errors, errors
 print('PASS browser')
