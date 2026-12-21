"""Stage an end on the actual offline client. Never capture the desktop pointer."""
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(offline=True,viewport={'width':1280,'height':720})
    page.add_init_script("Object.defineProperty(Element.prototype,'requestPointerLock',{value:async()=>{},configurable:false})")
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.goto(Path('Forge/build/Emberveil-Competitive-v014.html').resolve().as_uri())
    page.evaluate("court3=null")
    page.locator('.hero').nth(0).click()
    page.wait_for_function('tape?.frames.length>0',timeout=5000)
    page.keyboard.press('q')
    assert page.evaluate("localStorage.getItem(masteryKey)===null")
    page.locator('.hero').nth(0).click()
    page.evaluate("""()=>{
      const p=w.players[id]
      for(const q of w.players){q.dead=30}
      Object.assign(p,{dead:0,x:0,y:0})
      Object.assign(p.run,{goal:155,pivotal:300,point:300,contested:300})
      w.score[p.team]=99.99
    }""")
    page.wait_for_function('w.win>=0',timeout=5000)
    assert page.evaluate('records[0].marks===2 && records[0].rounds===1')
    page.evaluate('finishMastery()')
    assert page.evaluate('records[0].marks===2')
    page.screenshot(path='output/mastery.png')
    page.locator('#review').click()
    assert '155' in page.locator('#contribution').inner_text()
    page.reload()
    assert page.evaluate('records[0].marks===2 && records[1].marks===0')
    assert not errors,errors
    print('PASS early exit, goal credit, review, repeat finish and reload')
    browser.close()
