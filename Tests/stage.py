"""Capture an opening from the second line in the offline Basalt review build."""
from pathlib import Path
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
dest=root/'output/playwright/v014/video'
dest.mkdir(exist_ok=True,parents=True)
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome',args=['--use-angle=d3d11','--enable-gpu'])
    for idx,label in [(1,'Tala'),(2,'Sera')]:
        page=browser.new_page(offline=True,viewport=dict(width=1280,height=720))
        page.add_init_script("Object.defineProperty(Element.prototype,'requestPointerLock',{value:async()=>{},configurable:false})")
        page.goto((root/'Forge/build/Emberveil-Competitive-v014.html').as_uri()+'?n=5&west=1&east=2')
        page.locator('.hero').nth(idx).click()
        page.keyboard.down('w')
        page.wait_for_function('Math.hypot(w.players[id].x,w.players[id].y)<=8',timeout=6000)
        page.keyboard.up('w')
        page.wait_for_function('w.time>=1.3')
        page.keyboard.down('f')
        page.wait_for_function('w.time>=5')
        page.screenshot(path=dest/(label+'5-stage.jpg'),quality=92)
        page.wait_for_function('w.time>=8')
        print(label,page.evaluate('()=>{const p=w.players[id];return [w.time,p.hp,p.dead,p.contact,p.x,p.y]}'))
        page.close()
    browser.close()
