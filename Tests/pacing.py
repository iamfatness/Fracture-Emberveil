"""Run local headless Chrome on Windows with the system GPU. Sample both presentation paths."""
import argparse,json,statistics
from pathlib import Path
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--seconds',type=int,default=60)
parser.add_argument('--size',type=int,choices=[5,6],default=6)
parser.add_argument('--compare',action='store_true')
parser.add_argument('--reverse',action='store_true')
parser.add_argument('--output',type=Path,default=root/'output/pacing')
args=parser.parse_args()
args.output.mkdir(exist_ok=True,parents=True)
build=root/'Forge/build/Emberveil-Competitive-v014.html'
def run(b,mode):
    p=b.new_page(viewport={'width':1280,'height':720},offline=True)
    p.add_init_script("Object.defineProperty(Element.prototype,'requestPointerLock',{value:async()=>{},configurable:false})")
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.goto(build.as_uri()+f'?n={args.size}&west=1&east=2'+('&copyFrame' if mode=='copy' else ''))
    gpu=p.evaluate("""()=>{const gl=document.createElement('canvas').getContext('webgl2')
      return gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL)}""")
    assert 'SwiftShader' not in gpu,gpu
    p.locator('.hero').nth(0).click()
    p.keyboard.press('p')
    p.keyboard.down('f')
    p.keyboard.down('w')
    p.wait_for_timeout(2250)
    p.keyboard.up('w')
    prep=p.evaluate('renderStats.prepareMs')
    p.evaluate("""()=>{
      window.samples=[];window.tasks=[]
      new PerformanceObserver(list=>{for(const e of list.getEntries())tasks.push([e.startTime,e.duration])}).observe({type:'longtask'})
      let last
      requestAnimationFrame(function sample(t){
        if(!menu.hidden)return
        if(last)samples.push([t-last,renderStats.cpuMs,renderStats.gpuMs,renderStats.calls,renderStats.triangles,
          w.players[id].dead>0,performance.memory.usedJSHeapSize,renderStats.live,w.tick,t])
        last=t;requestAnimationFrame(sample)
      })
    }""")
    for second in range(args.seconds):
        if second%5==0:p.keyboard.press(['e','r','x'][second//5%3])
        if p.evaluate('menu.hidden && w.players[id].returning'):p.keyboard.down('w')
        p.wait_for_timeout(1000)
        p.keyboard.up('w')
        if p.evaluate('w.win>=0'):break
    assert not errors,errors
    rows,tasks,winner,score=p.evaluate('[samples,tasks,w.win,w.score]')
    p.screenshot(path=args.output/(mode+'.jpg'),quality=92)
    p.close()
    assert len(rows)>100 and (winner>=0 or sum(r[0] for r in rows)>=args.seconds*950),'short run without a winner'
    result={'requestedSeconds':args.seconds,'winner':winner,'score':score,'prepareMs':prep,'mode':mode,'renderer':gpu,'size':args.size,'longTasks':tasks}
    for name,sub in [('all',rows),('alive',[r for r in rows if not r[5]])]:
        dt,cpu,gpu_ms,calls,tris,dead,heap,live,tick,end=zip(*sub)
        q=statistics.quantiles(dt,n=100)
        gpu_ms=[v for v in gpu_ms if v is not None]
        result[name]=dict(frames=len(dt),seconds=sum(dt)/1000,fps=1000/statistics.mean(dt),p95=q[94],p99=q[98],maxMs=max(dt),
            cpu=statistics.median(cpu),gpu=statistics.median(gpu_ms) if gpu_ms else None,maxCalls=max(calls),maxTris=max(tris),
            peakJS=max(heap),over16=sum(t>16.667 for t in dt),over4=sum(t>1000/240 for t in dt))
    result['slow']=[dict(interval=r[0],tick=r[8],end=r[9],previousCPU=rows[i-1][1],previousCallbackEndLag=rows[i-1][7])
                    for i,r in enumerate(rows) if i and r[0]>16.667]
    (args.output/(mode+'.json')).write_text(json.dumps(result,indent=2))
    print(mode,result['all'],flush=True)

with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome',args=['--use-angle=d3d11','--enable-gpu','--disable-frame-rate-limit','--disable-gpu-vsync'])
    modes=['copy','layered'] if args.compare else ['layered']
    for mode in reversed(modes) if args.reverse else modes:run(b,mode)
    b.close()
