"""Deterministic GPU submission check. Run after npm ci in Forge and Web/build.py."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os,json
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'),args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 page=browser.new_page(viewport={'width':1280,'height':720})
 page.add_init_script("Object.defineProperty(Element.prototype,'requestPointerLock',{value:async()=>{},configurable:false})")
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
 page.evaluate("""()=>{
   quality.value='competitive'
   w=match(5,false,[1,2]);id=0;angle=0;pitch=0
   w.players.forEach(q=>q.dead=90)
   const put=(i,x,y)=>Object.assign(w.players[i],{x,y,dead:0})
   put(0,-14,0)
   put(1,-6,0)
   put(3,-4,0)
   put(5,-5,0)
   put(7,-9,8)
   const original=JSON.stringify(w)
   court3.prepare(w,0)
   if(JSON.stringify(w)!==original)throw Error('Warmup changed simulation')
   draw()
   const visible=renderStats.markers
   if(visible.some(m=>m.uid===7))throw Error('Nameplate leaked through pier')
   if(visible.length!==3)throw Error('Unexpected marker count '+visible.length)
   for(const a of visible)for(const b of visible)
    if(a!==b&&Math.abs(a.x-b.x)<66&&Math.abs(a.y-b.y)<18)throw Error('Overlapping health')
   const preview={...w,players:w.players.map(p=>({...p}))}
   preview.players[id].x=0
   draw(preview,w.players[id])
   if(renderStats.inRing)throw Error('Predicted camera counted for scoring')
   draw(w,preview.players[id])
   if(!renderStats.inRing)throw Error('Confirmed occupancy hidden')
   rememberPose(w.players)
   w.players[1].x+=.1;w.players[0].x+=.1;accumulator=1/120
   const before=JSON.stringify(w),frame=displayFrame(w,1/120)
   if(Math.abs(frame.players[1].x+5.95)>1e-6||Math.abs(frame.players[0].x+13.85)>1e-6||JSON.stringify(w)!==before)throw Error('Subtick presentation')
   w.players[1].x=8
   if(displayFrame(w,1/120).players[1].x!==8)throw Error('Teleported player interpolated')
 }""")
 assert not errors,errors
 browser.close()
