"""Render fixed viewpoints from the revival geometry study without changing game assets."""
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
out=root/'output/slots'
out.mkdir(exist_ok=True,parents=True)
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome',args=['--use-angle=d3d11','--enable-gpu'])
    page=browser.new_page(offline=True,viewport=dict(width=1280,height=720))
    page.add_init_script("Object.defineProperty(Element.prototype,'requestPointerLock',{value:async()=>{},configurable:false})")
    page.goto((root/'Forge/build/Emberveil-Competitive-v014.html').as_uri())
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    for label,offset in [('current',0),('pier',4.15)]:
        for view in ['center','rim','tank']:
            page.evaluate("""([offset,view])=>{
                menu.hidden=true
                w=match(5,false,[1,2])
                for(const p of w.players){
                    p.human=true
                    if(p.team){p.dead=60;continue}
                    if(offset){
                        p.y=[offset,-offset,offset,-offset-1.45,offset+1.45][p.slot]
                        if(!p.slot)p.x=-15.9
                    }
                }
                Object.assign(w.players[3],{x:view==='rim'?-4.9:0,y:0,dead:0})
                w.count=[0,1];w.zone=2
                id=view==='tank'?0:3
                angle=id===3?Math.PI:offset?Math.atan2(-offset,2.6):0
                pitch=0
                quality.value='competitive'
                draw()
                menu.hidden=false
            }""",[offset,view])
            page.add_style_tag(content='main{display:none!important} #hud,#worldLayer{visibility:visible!important}')
            page.screenshot(path=out/f'{view}-{label}.jpg',quality=92)
    assert not errors,errors
    browser.close()
