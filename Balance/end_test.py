"""Exercise a natural scoring tick from a staged final control state."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 page=browser.new_page(viewport={'width':1366,'height':768})
 page.add_init_script("Object.defineProperty(Element.prototype,'requestPointerLock',{value:async()=>{},configurable:false})")
 errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto((Path(__file__).resolve().parents[2]/'Emberveil-Scrim-Lab.html').as_uri())
 page.select_option('#spread','2')
 page.select_option('#side','1')
 page.select_option('#rule','trial')
 page.locator('.hero').nth(1).click()
 page.wait_for_function('menu.hidden && w.time>0')
 page.evaluate('''()=>{
  w.score[1]=99.99
  for(const q of w.players){q.x=q.team?9:-9;q.y=0}
  Object.assign(w.players[id],{x:0,y:0})
 }''')
 page.wait_for_selector('#review[open]')
 print(page.locator('#result').inner_text(),errors)
 assert page.locator('#result').inner_text().startswith('Victory')
 assert page.evaluate('statsLab.spread===2 && statsLab.score[0]===100')
 assert not errors
 browser.close()
