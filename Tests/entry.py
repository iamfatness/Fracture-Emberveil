from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    b=pw.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    p=b.new_page()
    p.add_init_script("Object.defineProperty(Element.prototype,'requestPointerLock',{value:async()=>{},configurable:false})")
    p.goto(Path('Forge/build/Emberveil-Competitive-v014.html').resolve().as_uri())
    p.locator('#sense').press('ArrowRight')
    p.locator('#fov').press('ArrowRight')
    p.reload()
    assert p.evaluate('[sensitivity,verticalFov]')==[1.05,74]
    p.evaluate("""()=>{
      for(let side=0;side<2;side++)for(let plan=0;plan<3;plan++){
        for(const hero of lineups[plan].slice(0,5)){
          const world=match(5,false,[plan,plan]),i=join(world,hero,side),q=world.players[i]
          world.players.forEach(other=>{if(q!==other)other.dead=30})
          const a=entryAngle(world,q),start=Math.abs(q.x)
          for(let j=0;j<100;j++)step(world,{[i]:{a,r:0,f:1}},1/60)
          if(start-Math.abs(q.x)<4.4)throw Error('Blocked spawn '+side+' '+hero)
        }
      }
    }""")
    print('PASS 30 isolated 5v5 openings and persistent aim settings')
    b.close()
