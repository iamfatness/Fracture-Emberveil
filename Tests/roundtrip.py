"""Run a full offline Dominion round, inspect the result, then rejoin a new match."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    b=pw.chromium.launch(channel="chrome",args=["--use-angle=d3d11","--enable-gpu"])
    p=b.new_page(viewport={"width":1280,"height":720},offline=True)
    p.add_init_script("Object.defineProperty(Element.prototype,'requestPointerLock',{value:async()=>{},configurable:false})")
    errors=[]
    p.on("pageerror",lambda e:errors.append(str(e)))
    p.goto(Path(sys.argv[1]).resolve().as_uri())
    p.select_option('#west','1')
    p.select_option('#east','2')
    p.locator('.hero').nth(0).click()
    p.keyboard.down('f')
    p.keyboard.down('w')
    p.wait_for_timeout(3100)
    p.keyboard.up('w')
    p.keyboard.press('e')
    p.keyboard.press('r')
    p.wait_for_function('w.win>=0 && !menu.hidden',timeout=300000)
    p.keyboard.up('f')
    print(p.evaluate("({time:w.time,score:w.score,winner:w.win,frames:tape.frames.length,summary:msg.textContent})"),flush=True)
    assert p.evaluate("Math.max(...w.score)>=100 && tape.frames.length>50 && !!court3")
    p.screenshot(path='output/round-end.jpg')
    p.locator('#review').click()
    p.locator('#seek').press('End')
    p.screenshot(path='output/round-review.jpg')
    p.get_by_text('Back to lobby').click()
    p.locator('.hero').nth(2).click()
    p.wait_for_function('w.win<0 && w.time>.1 && w.players[id].h===2')
    assert p.evaluate("tape.frames.length<10 && w.score.every(v=>v===0)")
    assert not errors,errors
    print('PASS offline full match, review and fresh Sera rematch')
    b.close()
