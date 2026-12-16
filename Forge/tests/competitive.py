from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=__import__('os').getenv('CHROMIUM'),args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 p=b.new_page(viewport={'width':1280,'height':720});errors=[]
 p.add_init_script("Object.defineProperty(Element.prototype,'requestPointerLock',{value:async()=>{},configurable:false})")
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.route('https://**/*',lambda r:r.abort())
 p.goto(Path(__file__).resolve().parents[1].joinpath('build/Emberveil-Competitive-v014.html').resolve().as_uri())
 p.locator('#inspect').click()
 p.locator('#freeze').click()
 for name in ['Guard','Impact','Sweep','Run','Idle']:
  p.select_option('#pose',name)
  p.evaluate('()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve(true))))')
  assert p.evaluate("document.querySelector('#preview').getContext('2d').getImageData(640,360,1,1).data[3]")>0
 p.locator('#distance').click()
 # Allow for slow frames during the distance change on software renderers.
 p.locator('#leave').click(timeout=90000)
 assert p.locator('#leave').is_hidden() and p.locator('#inspect').is_visible()
 p.select_option('#size','6');p.select_option('#arena','forge')
 # The Windows software renderer compiles the full court on first entry.
 p.locator('.hero').nth(1).click(timeout=90000)
 assert p.evaluate('menu.hidden && w.n===6 && w.forge && w.players[id].h===1 && !document.pointerLockElement')
 p.keyboard.press('p')
 p.keyboard.down('w');p.keyboard.press('Space');p.wait_for_function('keys.KeyW && w.players[id].lift>0');p.keyboard.up('w')
 p.wait_for_function('court3 && menu.hidden && w.n===6 && w.forge && w.time>.2 && showStats && stats.includes("FPS")')
 print(p.evaluate('[quality.value,renderStats.calls,renderStats.triangles,online]'),errors,flush=True)
 assert not errors
 b.close()
