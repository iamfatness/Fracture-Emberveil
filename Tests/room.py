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
    def wait(page, predicate, **options):
        print('Waiting for', predicate, flush=True)
        try:
            page.wait_for_function(predicate, **options)
        except Exception:
            # Never include a URL, token, room ID or player-supplied message.
            print('State', page.evaluate('''()=>({
               lobby:!menu.hidden,connected:sock?.readyState===1,tick:w?.tick,
               humans:w?.players.filter(q=>q.human).length,ackMs,
               age:Math.round(performance.now()-poseAt),waiting:renderStats.waiting
            })'''), 'page errors', len(errors), flush=True)
            raise

    with sync_playwright() as pw:
        flags=['--disable-background-timer-throttling','--disable-renderer-backgrounding',
               '--disable-backgrounding-occluded-windows']
        # Avoid sending thousands of classic canvas strips through software GL.
        if transport:
            b=pw.chromium.launch(args=[*flags,'--disable-accelerated-2d-canvas','--disable-gpu'])
        else:
            b=pw.chromium.launch(channel='chrome',args=[*flags,'--use-angle=d3d11'])
        errors=[]
        def client(delayed=False):
            p=b.new_page(ignore_https_errors=True,viewport=dict(width=1280,height=720))
            p.add_init_script("Object.defineProperty(Element.prototype,'requestPointerLock',{value:async()=>{},configurable:false})")
            p.on('pageerror',lambda e: errors.append(str(e).replace(token,'[redacted]')))
            p.route('https://cdn.jsdelivr.net/**',lambda r:r.fulfill(path=root/'Forge/node_modules/three/build'/r.request.url.split('/')[-1], content_type='application/javascript', headers={'access-control-allow-origin':'*'}))
            if delayed:
                p.add_init_script(path=root/'Tests/transport.js')
            p.goto(link)
            wait(p, "online && locked" if transport else "typeof court3==='function' && online && locked")
            return p
        delayed='--delay' in sys.argv
        print('Starting opposing client sessions',flush=True)
        a=client(delayed)
        z=client()
        a.locator('.hero').nth(0).click(timeout=90000)
        wait(a, 'menu.hidden&&w.players[id].h===0&&ackMs>0')
        z.locator('#team').select_option('1')
        z.locator('.hero').nth(1).click(timeout=90000)
        for p in [a,z]:
            wait(p, 'menu.hidden && w.players.filter(q=>q.human).length===2 && ackMs>0')
        assert a.evaluate('id')!=z.evaluate('id')
        wait(a, "deliveryStats(performance.now()).startsWith('SIM ')")
        print(a.evaluate('deliveryStats(performance.now())'),flush=True)
        a.keyboard.down('Shift')
        wait(z, 'w.players.some(q=>q.h===0&&q.human&&q.blocking)')
        a.keyboard.up('Shift')
        wait(z, 'w.players.some(q=>q.h===0&&q.human&&!q.blocking)')
        # Keep a record of what each client actually decoded. A slow test
        # coordinator can otherwise miss a crossing or a two-second guard.
        for p in (a,z):
            p.evaluate('''()=>{
              const track=acceptRemote
              window.seen={crossed:0,guard:0}
              acceptRemote=(state,at)=>{
                track(state,at)
                const sun=state.players.find(q=>q.team===0&&q.human&&q.h===0)
                if(sun&&!sun.dead&&Math.abs(sun.x)<12)seen.crossed=state.tick
                if(sun&&!sun.dead&&sun.active>0)seen.guard=state.tick
              }
            }''')
        a.keyboard.down('w')
        z.keyboard.down('f')
        if delayed:
            wait(a, 'view.players[id].x-w.players[id].x>.08 && ackMs>=80',timeout=4000)
            a.evaluate('net.pause=true')
            wait(a, 'renderStats.waiting && performance.now()-poseAt>200 && view.players[id].x===w.players[id].x',timeout=3000)
            before=a.evaluate('w.tick')
            a.wait_for_timeout(110)
            assert a.evaluate('w.tick')==before
            a.evaluate('net.resume()')
            wait(a, 'w.tick>'+str(before)+' && !renderStats.waiting && performance.now()-poseAt<100')
            print('PASS predicted advance, stale pose freeze and recovery after delayed delivery')
        wait(a, 'seen.crossed>0')
        wait(z, 'seen.crossed>0')
        a.keyboard.up('w')
        z.keyboard.up('f')
        wait(a, 'w.win<0 && !w.players[id].dead && !w.players[id].cd')
        after=z.evaluate('w.tick')
        a.keyboard.press('e')
        wait(z, 'seen.guard>'+str(after))
        def export(page):
            page.locator('#review').click()
            with page.expect_download() as d:page.locator('#saveTrace').click()
            raw=d.value.path().read_text(encoding='utf8')
            assert token not in raw and 'key=' not in raw and room not in raw
            page.get_by_text('Back to lobby').click()
            return json.loads(raw)
        wait(z, 'tape.frames.length>=4')
        z.keyboard.press('q')
        east=export(z)
        wait(a, 'w.players.filter(q=>q.human).length===1')
        z.locator('.hero').nth(1).click(timeout=90000)
        wait(a, 'w.players.filter(q=>q.human).length===2')
        a.keyboard.press('q')
        data=export(a)
        for trace in (data,east):
            assert trace['contribution']['alive']>0 and 'records' not in trace
            net=trace['network']
            assert net['inputAckMs']['samples']>0 and net['snapshotGapMs']['samples']>0
            assert net['correctionMeters']['samples']>0
            assert all(len(team['heroes'])==5 for team in trace['teams'])
            assert trace['objective']['contestedSeconds']>=trace['objective']['tiedSeconds']>=0
        if delayed:
            assert data['network']['snapshotGapMs']['max']>=200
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
