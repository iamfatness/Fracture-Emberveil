"""Comparable gameplay views. Fixed simulation poses, animated secondary movement."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('out',type=Path)
parser.add_argument('--build',type=Path,default=root/'Forge/build/Emberveil-Competitive-v014.html')
parser.add_argument('--quality',default='competitive')
parser.add_argument('--software',action='store_true')
args=parser.parse_args()
args.out.mkdir(exist_ok=True,parents=True)
with sync_playwright() as pw:
    browser=(pw.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
             if args.software else pw.chromium.launch(channel='chrome',args=['--enable-gpu','--use-angle=d3d11']))
    page=browser.new_page(offline=True,viewport=dict(width=1280,height=720))
    page.add_init_script("Object.defineProperty(Element.prototype,'requestPointerLock',{value:async()=>{},configurable:false})")
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(args.build.resolve().as_uri())
    page.add_style_tag(content='main{display:none!important} #hud,#worldLayer{visibility:visible!important}')
    page.evaluate("""qualityName=>{
        menu.hidden=true;w=match(5,false,[1,2]);id=join(w,0,0);angle=pitch=0
        quality.value=qualityName
        court3.prepare(w,id);feedback={};menu.hidden=false
    }""",args.quality)
    page.wait_for_function('renderStats.courtReady===true',timeout=90000)
    page.wait_for_timeout(700)
    for name in ['approach','flank','rivals','lineup','point','moon','skyJoin','front','ice','ember','full','guard','flankGuard']:
        result=page.evaluate("""name=>{
          menu.hidden=true
          for(const q of w.players)if(q.uid!==id)q.dead=15
          const p=w.players[id]
          court3.resetActors(p)
          Object.assign(p,{x:-7,y:0,h:name==='ice'?6:name==='ember'?1:0,active:name==='ice'?2:0})
          p.hp=heroes[p.h][4]
          const put=(i,h,x,y,a=Math.PI)=>Object.assign(w.players[i],{h,x,y,a,dead:0,hp:heroes[h][4]})
          pitch=angle=0
          if(name==='moon'){p.x=7;angle=Math.PI}
          if(name==='skyJoin'){angle=Math.PI/2;pitch=.33}
          if(name==='flank'){p.x=-10;p.y=1.2;angle=.96}
          if(name==='rivals'||name==='lineup'){
            const base=name==='rivals'?3:6
            put(1,base,-3.65,-1.63,2.8)
            put(3,base+1,-3.88,0)
            put(5,base+2,-3.55,1.7,-2.8)
          }
          if(['front','ice','ember'].includes(name)){
            put(1,0,-3.65,-1.63,2.8)
            put(3,1,-3.88,0)
            put(5,2,-3.55,1.7,-2.8)
          }
          if(name==='guard'||name==='flankGuard'){
            p.active=1.7
            put(1,0,-3.2,0,name==='guard'?Math.PI:Math.PI/2)
            w.players[1].active=1.7
          }
          if(name==='full'){
            p.x=-5.8
            for(let i=1;i<10;i++)put(i,[0,3,1,4,2,5,6,7,8,0][i],
                i%2?2.75:-1.35,((i>>1)-(i%2?2:2.5))*2.15,i%2?Math.PI:0)
          }
          if(name==='point'){
            p.x=-3.8
            put(1,3,1.7,-.8);put(3,6,4.7,1.8);put(5,5,5.7,-2.4)
            put(2,2,-1.2,1.96,.12);put(4,7,-.87,-2.19,.23)
          }
          w.count=[0,0]
          for(const q of w.players)if(!q.dead&&Math.hypot(q.x,q.y)<w.radius)w.count[q.team]++
          w.zone=w.count[0]?(w.count[1]?3:1):w.count[1]?2:0
          draw();menu.hidden=false;return [renderStats.calls,renderStats.triangles]
        }""",name)
        page.wait_for_timeout(180)
        page.evaluate('()=>{menu.hidden=true;draw();menu.hidden=false}')
        page.screenshot(path=args.out/(name+'.jpg'),quality=95,timeout=90000)
        assert result[0]>0 and result[1]>10000,result
        print(name,result)
    # Capture a real authoritative flank elimination and its sampled replay.
    page.evaluate("""()=>{
      menu.hidden=true
      w=match(5,false,[1,2]);id=join(w,0,0);tape=null
      for(const p of w.players){p.human=true;p.dead=15}
      const v=w.players[id]
      Object.assign(v,{dead:0,x:4,y:5,a:Math.PI/2,hp:10})
      Object.assign(w.players[3],{dead:0,h:1,x:6,y:5,a:Math.PI})
      Object.assign(w.players[4],{dead:0,h:2,x:9,y:5})
      angle=Math.PI/2;pitch=0
      capture(w,true)
      step(w,w.players.map(p=>({a:p.a,f:0,r:0,skill:p===v,fire:p.uid===3})),1/60)
      if(v.recap?.position.lane!=='blocked'||v.recap.position.veil!=='bypass')throw Error('Missing flank')
      capture(w,true)
      draw();menu.hidden=false
    }""")
    page.screenshot(path=args.out/'fallen.jpg',quality=95,timeout=90000)
    page.evaluate("""()=>{
      for(let i=0;i<305;i++){
        step(w,w.players.map(p=>({a:p.a,f:0,r:0})),1/60)
        capture(w)
      }
      document.querySelector('#review').click()
      document.querySelector('#exchange').click()
    }""")
    page.wait_for_function("document.querySelector('#playback').textContent==='Play'")
    assert page.evaluate("+document.querySelector('#seek').value===tape.localSummary.exchange.end")
    assert 'Fell first' in page.locator('#reviewCue').inner_text()
    page.screenshot(path=args.out/'exchange.jpg',quality=95,timeout=90000)
    assert not errors,errors
    browser.close()
