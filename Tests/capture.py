"""Capture local offline play with real inputs. Pass v013 or v014 and optionally --video."""
from pathlib import Path
import sys,json,statistics
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
version=sys.argv[1]
dest=root/'output/playwright'/version/('video' if '--video' in sys.argv else 'benchmark')
dest.mkdir(parents=True,exist_ok=True)
report=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',args=['--use-angle=d3d11','--enable-gpu','--disable-frame-rate-limit','--disable-gpu-vsync'])
 for h,n in [(0,5),(1,5),(2,5),(0,6)]:
  label=['Vael','Tala','Sera'][h]+str(n)
  size=dict(width=1280,height=720)
  p=b.new_page(viewport=size,**(dict(record_video_dir=dest,record_video_size=size) if '--video' in sys.argv else {}))
  p.add_init_script("Object.defineProperty(Element.prototype,'requestPointerLock',{value:async()=>{},configurable:false})")
  errors=[]
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.goto((root/f'Forge/build/Emberveil-Competitive-{version}.html').as_uri()+f'?n={n}&west=1')
  gpu=p.evaluate("""()=>{const gl=document.createElement('canvas').getContext('webgl2');return gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL)}""")
  if h==0 and n==5:p.screenshot(path=dest/'lobby.jpg')
  p.locator('.hero').nth(h).click()
  p.keyboard.down('w')
  p.wait_for_timeout(1300)
  p.keyboard.down('f')
  p.evaluate("""()=>{showStats=true;window.samples=[];let prev;requestAnimationFrame(function sample(t){
    if(prev)samples.push([t-prev,renderStats.calls,renderStats.triangles,renderStats.cpuMs??null,renderStats.gpuMs??null])
    prev=t;requestAnimationFrame(sample)})}""")
  if '--video' in sys.argv:p.screenshot(path=dest/(label+'-approach.jpg'))
  p.wait_for_timeout(1800)
  p.keyboard.press('e')
  p.wait_for_timeout(650)
  p.keyboard.up('w')
  p.keyboard.down('d')
  p.wait_for_timeout(420)
  p.keyboard.up('d')
  p.keyboard.press('r')
  p.wait_for_timeout(900)
  data=p.evaluate('()=>({frames:samples,time:w.time,players:w.players.length,h:w.players[id].h,heap:performance.memory?.usedJSHeapSize})')
  assert not errors and data['players']==2*n and data['h']==h,(errors,data['time'])
  dt,calls,tris,cpu,gpuMs=zip(*data.pop('frames'))
  for key,values in [('gpuMedianMs',gpuMs),('cpuRenderMedianMs',cpu)]:
   valid=[v for v in values if v is not None]
   data[key]=round(statistics.median(valid),3) if valid else None
  data.update(hero=label,gpu=gpu,fps=round(1000/statistics.mean(dt),1),p95=round(sorted(dt)[int(len(dt)*.95)],2),calls=max(calls),triangles=max(tris))
  print(data,flush=True)
  report.append(data)
  p.screenshot(path=dest/(label+'.jpg'),quality=90)
  p.close()
  if p.video:p.video.save_as(dest/(label+'.webm'));p.video.delete()
 b.close()
(dest/'metrics.json').write_text(json.dumps(report,indent=2))
