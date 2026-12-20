from pathlib import Path
from playwright.sync_api import sync_playwright
import os,json
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'),args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 p=b.new_page(viewport={'width':1366,'height':768})
 p.add_init_script("Object.defineProperty(Element.prototype,'requestPointerLock',{value:async()=>{},configurable:false})")
 errors=[]
 p.on('pageerror',lambda e:print(str(e)[:130]) or errors.append(str(e)[:140]))
 p.goto(Path('Forge/build/Emberveil-Competitive-v014.html').resolve().as_uri())
 p.select_option('#size','6');p.select_option('#arena','forge')
 # Software rendering on hosted Windows can spend over 30s in the synchronous
 # first click while preparing materials. Keep the real input and guard the result.
 p.locator('.hero').nth(3).click(timeout=90000)
 assert p.evaluate('menu.hidden && w.players[id].h===3 && w.forge && w.n===6')
 p.keyboard.press('r')
 p.wait_for_function('w.players[id].altCd>0')
 p.evaluate('w.players[id].charge=100')
 p.keyboard.press('x')
 p.wait_for_function('w.players[id].ults===1 && tape.frames.length>3',timeout=120000)
 p.keyboard.press('q')
 p.locator('#review').click()
 p.locator('#playback').click()
 p.wait_for_function('Number(document.querySelector("#seek").value)>0')
 p.locator('#seek').press('End')
 p.screenshot(path='output/review12.png')
 with p.expect_download() as download:p.locator('#saveTrace').click()
 data=json.loads(download.value.path().read_text())
 assert data['n']==6 and data['forge'] and 'key=' not in str(data)
 assert 'secondsOnPoint' in data['localSummary'] and data['radius']==5.2
 assert max(x['xCasts'] for f in data['frames'] for x in f['players'])==1
 assert data['localSummary']['ackP90Ms'] is None and not data['online']
 # Reopen with a synthetic elimination to exercise the review navigation deterministically.
 p.evaluate("""() => {
   document.querySelector('#analysis').close()
   const base=tape.frames[0]
   tape.frames=Array.from({length:21},(_,i)=>{
     const f=structuredClone(base)
     f.time=i/5
     f.tick=i*12
     const hero=f.players[tape.localSlot]
     hero.dead=i>=15
     if(hero.dead)hero.recap={killer:1}
     return f
   })
 }""")
 p.locator('#review').click()
 assert 'cut short' in p.locator('#roundStats').inner_text()
 p.get_by_label('Review an elimination').select_option('15')
 assert p.locator('#seek').input_value()=='5'
 p.screenshot(path='output/review-death.png')
 assert data['network'] is None
 assert not errors,errors
 print('PASS R, X, leave, play, scrub, JSON',len(data['frames']))
 b.close()
