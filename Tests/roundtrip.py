"""Run a full offline Dominion round, inspect the result, then rejoin a new match."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright

parser=argparse.ArgumentParser()
parser.add_argument('game',type=Path)
parser.add_argument('--software',action='store_true')
args=parser.parse_args()
with sync_playwright() as pw:
    if args.software:
        b=pw.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    else:
        b=pw.chromium.launch(channel="chrome",args=["--use-angle=d3d11","--enable-gpu"])
    p=b.new_page(viewport={"width":1280,"height":720},offline=True)
    p.add_init_script("Object.defineProperty(Element.prototype,'requestPointerLock',{value:async()=>{},configurable:false})")
    errors=[]
    p.on("pageerror",lambda e:errors.append(str(e)))
    p.goto(args.game.resolve().as_uri())
    if args.software:
        p.select_option('#quality','low')
        # Sample the production 3D renderer once per simulation second on CPU-only
        # runners. Input, simulation, replay capture and match end run every frame.
        p.evaluate('''()=>{
            const render=draw
            let next=0
            window.drawnTicks=[]
            draw=(state,...args)=>{
                if(state.tick<next&&state.tick>=drawnTicks.at(-1)&&state.win<0)return
                render(state,...args)
                drawnTicks.push(state.tick)
                next=state.tick+60
            }
        }''')
    p.select_option('#west','1')
    p.select_option('#east','2')
    p.locator('.hero').nth(0).click(timeout=90000)
    assert p.evaluate('menu.hidden && w.n===5 && !w.forge && w.players[id].h===0 && !!court3 && !document.pointerLockElement')
    p.keyboard.down('f')
    p.keyboard.down('w')
    p.wait_for_function('w.time>=3.1',timeout=120000)
    p.keyboard.up('w')
    p.keyboard.press('e')
    p.keyboard.press('r')
    p.wait_for_function('w.win>=0 && !menu.hidden',timeout=900000 if args.software else 300000)
    p.keyboard.up('f')
    print(p.evaluate("({time:w.time,score:w.score,winner:w.win,frames:tape.frames.length,summary:msg.textContent})"),flush=True)
    assert p.evaluate("Math.max(...w.score)>=100 && tape.frames.length>50 && !!court3")
    if args.software:
        assert p.evaluate('drawnTicks.length>20 && drawnTicks.at(-1)===w.tick && renderStats.triangles>0')
        print('Software 3D samples',p.evaluate('drawnTicks.length'),flush=True)
    p.screenshot(path='output/round-end.jpg',timeout=90000)
    p.locator('#review').click()
    p.locator('#seek').press('End')
    p.screenshot(path='output/round-review.jpg')
    p.get_by_text('Back to lobby').click()
    p.locator('.hero').nth(2).click(timeout=90000)
    p.wait_for_function('w.win<0 && w.time>.1 && w.players[id].h===2')
    assert p.evaluate("tape.frames.length<10 && w.score.every(v=>v===0)")
    assert p.evaluate('!document.pointerLockElement && navigator.webdriver')
    assert not errors,errors
    print('PASS offline full match, review and fresh Sera rematch')
    b.close()
