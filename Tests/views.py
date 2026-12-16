import sys
from playwright.sync_api import sync_playwright
from pathlib import Path
import base64
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/tmp/chromium',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 p=b.new_page(viewport={'width':1366,'height':768});p.on('pageerror',lambda e:print(str(e)[:140]))
 p.add_init_script("Object.defineProperty(Element.prototype,'requestPointerLock',{value:async()=>{},configurable:false})")
 p.goto(Path(sys.argv[1]).resolve().as_uri())
 for n in [6,3,5]:
  for t in [0,1]:
   img=p.evaluate('''([n,t])=>{
     w=match(n,n===5,[1,2]);id=t?0:4;keys={};for(let j=0;j<390;j++)step(w,{},1/60);
     let q=w.players[id];angle=Math.atan2(-q.y,-q.x);pitch=0;
     for(let k=0;k<3;k++)draw();return c.toDataURL("image/jpeg",.84).split(",")[1]
   }''',[n,t])
   Path('/tmp/'+sys.argv[2]+str(n)+str(t)+'.jpg').write_bytes(base64.b64decode(img))
   print(n,t,flush=True)
 b.close()
