"""Record offline Basalt with the actual Web Audio output. No system sound or microphone."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright
import subprocess
root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('output',type=Path)
parser.add_argument('--build',type=Path,default=root/'Forge/build/Emberveil-Competitive-v014.html')
mode=parser.add_mutually_exclusive_group()
mode.add_argument('--movement',action='store_true',help='Record a strafe, reversal, jump, landing and ability on three heroes')
mode.add_argument('--drill',action='store_true',help='Drive Vael with local bot intent for a full round')
args=parser.parse_args()
out=args.output.resolve()
out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome',args=['--use-angle=d3d11','--enable-gpu'])
    clips=[]
    for hero,duration in ([(0,0)] if args.drill else [(0,8),(3,8),(2,8)] if args.movement else [(0,14),(1,9),(2,9),(6,10),(7,10)]):
        page=browser.new_page(offline=True,viewport={'width':1280,'height':720})
        page.add_init_script("Object.defineProperty(Element.prototype,'requestPointerLock',{value:async()=>{},configurable:false})")
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.add_init_script("""(()=>{
          const connect=AudioNode.prototype.connect
          AudioNode.prototype.connect=function(destination,...args){
            if(destination===this.context.destination && this instanceof DynamicsCompressorNode){
              window.audioTap=this.context.createMediaStreamDestination()
              connect.call(this,audioTap)
            }
            return connect.call(this,destination,...args)
          }
        })()""")
        page.goto(args.build.resolve().as_uri()+'?n=5&west=1&east=2')
        page.locator('.hero').nth(hero).click()
        page.wait_for_function("audioCtx.state==='running' && window.audioTap")
        page.evaluate("""()=>{
          const composite=document.createElement('canvas')
          composite.width=1280;composite.height=720
          const target=composite.getContext('2d',{alpha:false})
          const stream=composite.captureStream(30)
          stream.addTrack(audioTap.stream.getAudioTracks()[0])
          const chunks=[],rec=new MediaRecorder(stream,{mimeType:'video/webm;codecs=vp8,opus',videoBitsPerSecond:6500000})
          rec.ondataavailable=e=>chunks.push(e.data)
          const original=draw
          let last=0
          draw=function(...args){
            original(...args)
            if(performance.now()-last<29)return
            last=performance.now()
            target.drawImage(document.querySelector('#worldLayer'),0,0)
            target.drawImage(c,0,0)
          }
          rec.onstop=()=>{
            const link=document.createElement('a')
            link.href=URL.createObjectURL(new Blob(chunks,{type:'video/webm'}))
            link.download='clip.webm';link.click()
          }
          window.finishClip=()=>{draw=original;rec.stop()}
          rec.start()
        }""")
        if args.movement:
            page.keyboard.down('w')
            page.keyboard.down('a')
            page.wait_for_function('w.time>=.45')
            page.keyboard.up('a')
            page.keyboard.down('d')
            page.wait_for_function('w.time>=.82')
            page.keyboard.press('Space')
            page.wait_for_function('w.time>=1.14')
            page.keyboard.up('d')
            assert page.evaluate('w.players[id].lift>.25')
            page.wait_for_function('w.time>=1.62')
            assert page.evaluate('w.players[id].land>0')
            page.screenshot(path=out/f'landing-{hero}.jpg',quality=95)
            page.wait_for_function('w.time>=1.87')
            page.keyboard.up('w')
            page.keyboard.down('f')
            page.wait_for_function('w.time>=2.32')
            page.keyboard.press('e')
            page.wait_for_function('w.players[id].cd>0',timeout=3500)
            page.screenshot(path=out/f'cast-{hero}.jpg',quality=95)
            page.keyboard.down('w')
            page.wait_for_function('w.time>=3.4')
            page.keyboard.up('w')
            page.keyboard.press('r')
            page.wait_for_function(f'w.time>={duration}')
        elif args.drill:
            page.evaluate("""()=>{
              // Local simulation only. Drive input axes without changing rules or snapshots.
              if(online||location.protocol!=='file:')throw Error('Offline drill only')
              let prior=performance.now(),order,tick=-6
              requestAnimationFrame(function train(now){
                if(!menu.hidden||w.win>=0)return
                const dt=Math.min(.05,(now-prior)*.001)
                prior=now
                if(w.tick-tick>=6){
                  order=decide(w,w.plans,17,Math.floor(w.tick/6),ray,heroes)[id]
                  tick=w.tick
                }
                if(!order||w.players[id].dead)keys={}
                else{
                  const delta=Math.atan2(Math.sin(order.a-angle),Math.cos(order.a-angle))
                  angle+=Math.max(-dt*3.7,Math.min(dt*3.7,delta))
                  pitch=order.pitch||0
                  const turn=order.a-angle
                  keys={KeyW:Math.cos(turn)*order.f-Math.sin(turn)*order.r,
                        KeyD:Math.sin(turn)*order.f+Math.cos(turn)*order.r,
                        KeyF:order.fire&&Math.abs(delta)<.36,KeyE:order.skill}
                  altTap=order.alt;ultTap=order.ultimate
                }
                requestAnimationFrame(train)
              })
            }""")
            page.wait_for_function('w.win>=0',timeout=740000)
            print('Vael drill',page.evaluate('({score:w.score,sweeps:w.players[id].shot,ults:w.players[id].ults,downs:tape.frames.filter((f,i)=>i&&f.players[id].dead&&!tape.frames[i-1].players[id].dead).length})'))
        else:
            page.keyboard.down('w')
            if hero in [1,2]:
                page.wait_for_function('Math.hypot(w.players[id].x,w.players[id].y)<=8')
                page.keyboard.up('w')
            page.wait_for_function('w.time>=1.3')
            page.keyboard.down('f')
            if hero not in [1,2]:
                page.wait_for_function('w.time>=2.97')
                page.keyboard.up('w')
            page.wait_for_function('w.time>=3.3')
            page.keyboard.press('e')
            page.wait_for_function('w.time>=4.7')
            page.keyboard.press('r')
            page.wait_for_function('w.time>=5.1')
            page.screenshot(path=out/f'hero-{hero}.jpg',quality=95)
            if hero==0:
                page.wait_for_function('w.time>=6')
                page.keyboard.up('f')
                page.wait_for_function('w.time>=7')
                page.keyboard.down('w')
                page.wait_for_function('w.time>=10.3')
                page.keyboard.up('w')
                page.keyboard.down('f')
            page.wait_for_function(f'w.time>={duration}')
        with page.expect_download() as download:page.evaluate("finishClip()")
        name=f'hero-{hero}.webm'
        download.value.save_as(out/name)
        assert not errors,errors
        print(name,page.evaluate('[w.time,w.players[id].contact,w.players[id].kills,w.players[id].heal]'),flush=True)
        clips.append("file '"+name+"'")
        page.close()
    browser.close()
(out/'sequence.txt').write_text('\n'.join(clips)+'\n')
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',str(out/'sequence.txt'),
                '-map','0:v:0','-map','0:a:0','-c:v','libx264','-threads','4','-r','30','-crf','18','-preset','veryfast',
                '-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',str(out/'Basalt.mp4')],check=True)
