from pathlib import Path
from playwright.sync_api import sync_playwright
import os,json
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 p=b.new_page(viewport={'width':1366,'height':768})
 p.add_init_script("Object.defineProperty(Element.prototype,'requestPointerLock',{value:async()=>{},configurable:false})")
 errors=[]
 p.on('pageerror',lambda e:print(str(e)[:120],flush=True) or errors.append(str(e)))
 p.route('https://**/*',lambda r:r.abort())
 p.set_default_timeout(65000)
 p.goto((Path(__file__).resolve().parents[2]/'Emberveil-Scrim-Lab.html').as_uri())
 print(errors,p.evaluate('[typeof court3,document.querySelectorAll(".hero").length]'),flush=True)
 p.wait_for_function("typeof court3==='function'")
 p.screenshot(path='/tmp/lab-start.jpg')
 for i,size in enumerate([5,3,6]):
  p.select_option('#size',str(size));p.select_option('#arena','forge' if i==1 else 'court')
  p.select_option('#ours',str(i));p.select_option('#foes',str((i+2)%3))
  p.select_option('#rule','trial' if i!=1 else 'baseline')
  p.locator('.hero').nth(i).click()
  print('enter',i,flush=True)
  p.keyboard.down('w')
  p.wait_for_function('menu.hidden && w.time>.17 && Math.abs(w.players[id].x)<9.95')
  p.keyboard.up('w')
  p.keyboard.press('e')
  p.wait_for_function('w.players[id].cd>0')
  p.keyboard.press('q')
  p.wait_for_selector('#review[open]')
  print(p.locator('#result').inner_text(),flush=True)
  if i==0:
   p.select_option('#clarity','Yes')
   with p.expect_download() as dl:p.locator('#export').click()
   row=json.loads(dl.value.path().read_text())
   assert row['size']==5 and row['clarity']=='Yes' and row['result']=='Stopped early'
   p.locator('#swap').click()
   p.wait_for_function('menu.hidden && w.players[id].team===1 && w.time>.1')
   p.keyboard.press('q')
  p.locator('#back').click()
 assert not errors,errors
 print('PASS browser')
 b.close()
