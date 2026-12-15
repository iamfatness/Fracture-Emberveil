"""Deterministic GPU submission check. Run after npm ci in Forge and Web/build.py."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os,json
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'),args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 page=browser.new_page(viewport={'width':1280,'height':720})
 errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.route('https://cdn.jsdelivr.net/**',lambda route:route.fulfill(path=root/'Forge/node_modules/three/build'/route.request.url.split('/')[-1],content_type='application/javascript',headers={'access-control-allow-origin':'*'}))
 page.goto((root/'Web/Basalt-Court.html').as_uri())
 page.wait_for_function("typeof court3==='function'")
 results=page.evaluate("""()=>{
 w=match(6,false,[0,2]);id=0;angle=0
 w.players.forEach((q,i)=>{q.x=i===0?-4:i%3;q.y=i===0?0:(i%4-1.5)*1.1;q.active=1})
 let out={}
 function count(){draw();return [renderStats.calls,renderStats.triangles]}
 for(let name of ['competitive','high','medium','epic','low','competitive']){
  quality.value=name;out[name]=count()
 }
 angle=Math.PI;out.away=count()
 angle=0;w.players[0].x=-11;out.far=count()
 showStats=true;performanceHUD(500,16);if(!stats.includes('FPS'))throw Error('HUD')
 return out
}""")
 print(json.dumps(results),flush=True)
 assert results['competitive'][0]<400 and results['competitive'][1]<200000
 assert results['far'][1]<results['competitive'][1] and results['away'][1]<results['far'][1]
 assert not errors,errors
 browser.close()
