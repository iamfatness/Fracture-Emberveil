"""Fixed 5v5 views for the horizon seam and side silhouette."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import argparse,base64
root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('out',type=Path)
parser.add_argument('--software',action='store_true')
args=parser.parse_args()
out=args.out
out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as pw:
    browser=(pw.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
             if args.software else pw.chromium.launch(channel='chrome',args=['--enable-gpu','--use-angle=d3d11']))
    page=browser.new_page(offline=True,viewport=dict(width=960,height=540))
    page.add_init_script("Object.defineProperty(Element.prototype,'requestPointerLock',{value:async()=>{},configurable:false})")
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto((root/'Forge/build/Emberveil-Competitive-v014.html').as_uri())
    page.add_style_tag(content='main{display:none!important} #hud,#worldLayer{visibility:visible!important}')
    page.evaluate("""()=>{
        menu.hidden=true
        w=match(5,false,[1,2]);id=join(w,0,0);angle=0
        for(const q of w.players)if(q.uid!==id)q.dead=15
        const actor=w.players.find(q=>q.team!==w.players[id].team)
        Object.assign(actor,{h:7,hp:heroes[7][4],dead:0,x:-4.4,y:-.35,a:Math.PI/2,vz:4})
        Object.assign(w.players[id],{x:-7,y:0})
        quality.value='competitive'
        court3.prepare(w,id)
        feedback={}
        menu.hidden=false
    }""")
    page.wait_for_timeout(600)
    for name,tilt,forge in [('level',0,False),('up',.49,False),('zenith',1.1,True)]:
        page.evaluate("""([tilt,forge])=>{
          menu.hidden=true;pitch=tilt;w.forge=forge;draw();menu.hidden=false
        }""",[tilt,forge])
        shot=page.screenshot(path=out/(name+'.png'),timeout=90000 if args.software else 30000)
        dark=page.evaluate('''async encoded=>{
          const image=new Image()
          image.src='data:image/png;base64,'+encoded
          await image.decode()
          const ctx=document.createElement('canvas').getContext('2d')
          ctx.drawImage(image,-380,-92)
          const data=ctx.getImageData(0,0,200,40).data
          let black=0
          for(let i=0;i<data.length;i+=4)if(data[i]+data[i+1]+data[i+2]<12)black++
          return black
        }''',base64.b64encode(shot).decode())
        assert dark<80,(name,dark)
    assert not errors,errors
    browser.close()
