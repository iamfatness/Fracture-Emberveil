"""Isolated first-person cast poses against a fixed Basalt view. No gameplay timing claims."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import argparse,subprocess
root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('destination',type=Path)
args=parser.parse_args()
out=args.destination
out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome',args=['--enable-gpu','--use-angle=d3d11'])
    page=browser.new_page(offline=True,viewport=dict(width=1280,height=720))
    page.add_init_script("Object.defineProperty(Element.prototype,'requestPointerLock',{value:async()=>{},configurable:false})")
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto((root/'Forge/build/Emberveil-Competitive-v014.html').as_uri())
    page.add_style_tag(content='main{display:none!important} #hud,#worldLayer{visibility:visible!important}')
    for phase in ['idle','cast']:
        for hero in range(9):
            result=page.evaluate("""([h,phase])=>{
              menu.hidden=true
              w=match(5,false,[1,2]);id=join(w,h,0);pitch=angle=0
              for(const q of w.players)if(q.uid!==id)q.dead=15
              const p=w.players[id]
              Object.assign(p,{x:-7,y:0,hp:heroes[h][4],shot:phase==='cast'?1:0})
              quality.value='competitive'
              court3.prepare(w,id)
              feedback={}
              localCast=phase==='cast'?performance.now()-heroes[h][7]*325:0
              draw()
              menu.hidden=false
              return [heroes[h][0],renderStats.calls,renderStats.triangles]
            }""",[hero,phase])
            assert result[1]<400 and result[2]<200000,result
            page.screenshot(path=out/f'{phase}-{hero}.jpg',quality=94)
        subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(out/(phase+'-%d.jpg')),'-vf','scale=480:270,tile=3x3','-frames:v','1',str(out/(phase+'.jpg'))],check=True)
    assert not errors,errors
    browser.close()
