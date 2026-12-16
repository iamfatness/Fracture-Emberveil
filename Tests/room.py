"""Two real Chrome clients on an isolated HTTPS Worker. Does not load production configuration."""
from pathlib import Path
import secrets, subprocess, uuid, json, sys
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Balance/slice'))
from session import analyze
token=secrets.token_hex(32)
room=str(uuid.uuid4())
host=subprocess.Popen(['node','Ops/loopback.mjs'],cwd=root,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
try:
    host.stdin.write(token+'\n')
    host.stdin.flush()
    origin=host.stdout.readline().strip()
    assert origin.startswith('https://127.0.0.1:'),'Local Worker failed to start'
    link=f'{origin}/?room={room}&key={token}&west=1&east=2&n=5'
    transport='--transport' in sys.argv
    if transport:
        link+='&classic'
    with sync_playwright() as pw:
        b=pw.chromium.launch(args=['--disable-background-timer-throttling','--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows']) if transport else pw.chromium.launch(channel='chrome',args=['--use-angle=d3d11','--disable-background-timer-throttling','--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows'])
        errors=[]
        def client(delayed=False):
            p=b.new_page(ignore_https_errors=True,viewport=dict(width=1280,height=720))
            p.add_init_script("Object.defineProperty(Element.prototype,'requestPointerLock',{value:async()=>{},configurable:false})")
            p.on('pageerror',lambda e: errors.append(str(e).replace(token,'[redacted]')))
            p.route('https://cdn.jsdelivr.net/**',lambda r:r.fulfill(path=root/'Forge/node_modules/three/build'/r.request.url.split('/')[-1], content_type='application/javascript', headers={'access-control-allow-origin':'*'}))
            if delayed:
                p.add_init_script(path=root/'Tests/transport.js')
            p.goto(link)
            p.wait_for_function("online && locked" if transport else "typeof court3==='function' && online && locked")
            return p
        delayed='--delay' in sys.argv
        a=client(delayed)
        z=client()
        a.locator('.hero').nth(0).click()
        a.wait_for_function('menu.hidden&&w.players[id].h===0&&ackMs>0')
        z.locator('#team').select_option('1')
        z.locator('.hero').nth(1).click()
        for p in [a,z]:
            p.wait_for_function('menu.hidden && w.players.filter(q=>q.human).length===2 && ackMs>0')
        assert a.evaluate('id')!=z.evaluate('id')
        a.wait_for_function("deliveryStats(performance.now()).startsWith('SIM ')")
        print(a.evaluate('deliveryStats(performance.now())'),flush=True)
        a.keyboard.down('w')
        z.keyboard.down('f')
        if delayed:
            a.wait_for_function('view.players[id].x-w.players[id].x>.08 && ackMs>=80',timeout=4000)
            a.evaluate('net.pause=true')
            a.wait_for_function('renderStats.waiting && performance.now()-poseAt>200 && view.players[id].x===w.players[id].x',timeout=3000)
            before=a.evaluate('w.tick')
            a.wait_for_timeout(110)
            assert a.evaluate('w.tick')==before
            a.evaluate('net.resume()')
            a.wait_for_function('w.tick>'+str(before)+' && !renderStats.waiting && performance.now()-poseAt<100')
            print('PASS predicted advance, stale pose freeze and recovery after delayed delivery')
        a.wait_for_function('Math.abs(w.players[id].x)<12')
        z.wait_for_function('w.players.some(q=>q.human&&q.team===0&&Math.abs(q.x)<12)')
        a.keyboard.up('w')
        z.keyboard.up('f')
        a.keyboard.press('e')
        z.wait_for_function('w.players.some(q=>q.human&&q.team===0&&q.active>0)')
        def export(page):
            page.locator('#review').click()
            with page.expect_download() as d:page.locator('#saveTrace').click()
            raw=d.value.path().read_text(encoding='utf8')
            assert token not in raw and 'key=' not in raw and room not in raw
            page.get_by_text('Back to lobby').click()
            return json.loads(raw)
        z.wait_for_function('tape.frames.length>=4')
        z.keyboard.press('q')
        east=export(z)
        a.wait_for_function('w.players.filter(q=>q.human).length===1')
        z.locator('.hero').nth(1).click()
        a.wait_for_function('w.players.filter(q=>q.human).length===2')
        a.keyboard.press('q')
        data=export(a)
        report=analyze([data,east])
        assert report['alignment']=='round ID' and report['observedSeconds']>0
        assert data['roundId'] not in json.dumps(report)
        print('PASS linked opposing exports',report['uniqueTicks'],'ticks')
        assert not errors,errors
        assert data['online'] and data['localSummary']['ackP90Ms']>0
        print('PASS local TLS join, opposing slots, movement, guard, leave, rejoin and private export',len(data['frames']),'frames, ACK P90',data['localSummary']['ackP90Ms'],'ms')
        b.close()
except Exception as e:
    raise RuntimeError(str(e).replace(token,'[redacted]')) from None
finally:
    host.stdin.close()
    host.wait(timeout=12)
