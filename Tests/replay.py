from pathlib import Path
from playwright.sync_api import sync_playwright
import os,json
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/tmp/chromium'),args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 p=b.new_page(viewport={'width':1366,'height':768})
 errors=[]
 p.on('pageerror',lambda e:print(str(e)[:130]) or errors.append(str(e)[:140]))
 p.goto(Path('Forge/build/Emberveil-Competitive-v013.html').resolve().as_uri())
 p.select_option('#size','6');p.select_option('#arena','forge')
 p.locator('.hero').nth(3).click()
 p.keyboard.press('r')
 p.wait_for_function('w.players[id].altCd>0')
 p.evaluate('w.players[id].charge=100')
 p.keyboard.press('x')
 p.wait_for_function('w.players[id].ults===1 && tape.frames.length>3')
 p.keyboard.press('q')
 p.locator('#review').click()
 p.locator('#playback').click()
 p.wait_for_function('Number(document.querySelector("#seek").value)>0')
 p.locator('#seek').press('End')
 p.screenshot(path='/tmp/review12.png')
 with p.expect_download() as download:p.locator('#saveTrace').click()
 data=json.loads(download.value.path().read_text())
 assert data['network'] is None and len(data['teams'][0]['heroes'])==6
 assert data['objective']['contestedSeconds']>=data['objective']['tiedSeconds']>=0
 assert data['n']==6 and data['forge'] and 'key=' not in str(data)
 assert 'secondsOnPoint' in data['localSummary'] and data['radius']==5.2
 assert max(x['xCasts'] for f in data['frames'] for x in f['players'])==1
 assert not errors,errors
 print('PASS R, X, leave, play, scrub, JSON',len(data['frames']))
 b.close()
