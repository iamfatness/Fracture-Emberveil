from pathlib import Path
from playwright.sync_api import sync_playwright
import os
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'),args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 p=b.new_page(viewport={'width':1366,'height':768});errors=[]
 p.add_init_script("Object.defineProperty(Element.prototype,'requestPointerLock',{value:async()=>{},configurable:false})")
 p.on('pageerror',lambda e:print(str(e)[:210]) or errors.append(str(e)))
 p.on('console',lambda m:print(m.text[:160]) if m.type=='error' else None)
 p.goto(Path('Forge/build/Emberveil-Competitive-v014.html').resolve().as_uri())
 p.screenshot(path='output/roster10.jpg')
 print(p.evaluate('[typeof court3,document.querySelectorAll(".hero").length]'))
 print(p.evaluate("""()=>{const samples=[];for(let h=0;h<9;h++){
 const a=h%3,b=(a+1)%3;w=match(6,false,[a,b]);id=join(w,h,0);angle=0;keys={Tab:1}
 if(id<0||w.players[id].h!==h)throw Error('hero selection')
 const cmd={a:0,r:0,f:1,fire:true,skill:true,jump:true}
 for(let k=0;k<3;k++)step(w,{[id]:cmd},1/60)
 draw();samples.push([h,w.players[id].cd,renderStats.calls,renderStats.triangles])
 }return samples}"""))
 assert not errors
 b.close()
