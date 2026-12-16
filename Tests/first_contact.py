"""Measure first contact and guard in fresh Chrome processes, including the approach."""
import argparse, json
from pathlib import Path
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('build',type=Path,nargs='?',default=root/'Forge/build/Emberveil-Competitive-v014.html')
parser.add_argument('--output',type=Path,default=root/'output/first-contact')
args=parser.parse_args()
args.output.mkdir(parents=True,exist_ok=True)
with sync_playwright() as pw:
    for i in range(3):
        browser=pw.chromium.launch(channel='chrome',args=['--use-angle=d3d11','--enable-gpu','--disable-frame-rate-limit','--disable-gpu-vsync'])
        page=browser.new_page(offline=True,viewport={'width':1280,'height':720})
        page.add_init_script("Object.defineProperty(Element.prototype,'requestPointerLock',{value:async()=>{},configurable:false})")
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(args.build.resolve().as_uri()+'?n=6&west=1&east=2')
        page.evaluate("""()=>{
          window.framesSeen=[]
          const original=draw
          draw=function(...args){
            const start=performance.now()
            original(...args)
            const q=w.players[id]
            framesSeen.push([w.tick,performance.now()-start,q.hurt,!!q.active])
          }
        }""")
        page.locator('.hero').first.click()
        page.keyboard.press('p')
        page.keyboard.down('f')
        page.keyboard.down('w')
        page.wait_for_timeout(2250)
        page.keyboard.up('w')
        page.wait_for_timeout(i*200)
        page.keyboard.press('e')
        page.wait_for_function('w.players[id].active>0')
        page.wait_for_timeout(350)
        page.screenshot(path=args.output/f'guard-{i}.jpg',quality=92)
        rows=page.evaluate('framesSeen')
        assert not errors,errors
        result={}
        for event,column in [('damage',2),('guard',3)]:
            tick=next(r[0] for r in rows if r[column])
            result[event]={'tick':tick,'peakDrawMs':round(max(r[1] for r in rows if tick-2<=r[0]<=tick+8),2)}
        result['firstSecondMaxMs']=round(max(r[1] for r in rows if r[0]<60),2)
        print(result,flush=True)
        (args.output/f'run-{i}.json').write_text(json.dumps(result))
        browser.close()
