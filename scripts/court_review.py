"""Pack two sets of Tests/court.py captures into a private, offline A/B viewer."""
import argparse,base64,json
from pathlib import Path
parser=argparse.ArgumentParser()
parser.add_argument('earlier',type=Path)
parser.add_argument('current',type=Path)
parser.add_argument('out',type=Path)
args=parser.parse_args()
def url(folder,stem):
    return 'data:image/jpeg;base64,'+base64.b64encode((folder/(stem+'.jpg')).read_bytes()).decode()
views={label:[url(path,stem) for path in (args.earlier,args.current)]
       for stem,label in [('point','On point'),('approach','Approach'),('flank','Flank'),('rivals','Dive heroes'),('lineup','Armor detail')]}
args.out.write_text("""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Emberveil · Basalt Court</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#090e17;color:#f4ede2;font:16px system-ui}
main{max-width:1350px;padding:2.8vw;margin:auto}
header,nav,footer{display:flex;flex-wrap:wrap;align-items:center;gap:8px}
header{justify-content:space-between;border-bottom:1px solid #374154;padding-bottom:14px}
header,small{letter-spacing:.17em;font:12px monospace;color:#e5bc75}
h1{font:400 clamp(30px,4vw,56px) Georgia;margin:22px 0 16px}
button{color:inherit;background:#152030;border:1px solid #39485b;font:600 14px system-ui;padding:10px 14px;cursor:pointer}
button[aria-pressed=true]{color:#101722;background:#ecc081;border-color:#ecc081}
figure{position:relative;aspect-ratio:16/9;margin:16px 0 6px;overflow:hidden;--split:38%}
img{display:block;position:absolute;width:100%;height:100%;inset:0}
#old{clip-path:inset(0 calc(100% - var(--split)) 0 0)}
#bar{position:absolute;left:var(--split);height:100%;top:0;border-left:2px solid #fff4c3;filter:drop-shadow(0 0 4px #000)}
input{width:100%;margin:0;accent-color:#ecc081;cursor:ew-resize}
footer{justify-content:space-between;color:#b5c5d5;font-size:14px}
p{max-width:75ch;color:#aabcd0;font-size:14px;line-height:1.55}
</style><main>
<header><span>EMBERVEIL &nbsp; / &nbsp; FRACTURE</span><span>PRIVATE &nbsp; · &nbsp; 0.14</span></header>
<h1>Basalt Court</h1><nav aria-label="Camera view"></nav>
<figure><img id="now" alt="Updated gameplay"><img id="old" alt="Earlier gameplay"><div id="bar"></div></figure>
<input type="range" min="0" max="100" value="38" aria-label="Portion of earlier view">
<footer><button id="before">Earlier</button><span>Drag to compare</span><button id="after">Updated</button></footer>
<p>Fixed cameras and staged characters in the playable browser renderer. Both captures use the Competitive preset at 1280 × 720. Idle movement, particles and lighting can vary between frames.</p>
</main><script>
const frames=DATA,nav=document.querySelector('nav'),range=document.querySelector('input')
const slide=()=>document.querySelector('figure').style.setProperty('--split',range.value+'%')
range.oninput=slide
for(const [name,images] of Object.entries(frames)){
 const b=document.createElement('button')
 b.textContent=name
 b.onclick=()=>{
  for(const e of nav.children)e.setAttribute('aria-pressed',String(e===b))
  document.querySelector('#old').src=images[0];document.querySelector('#now').src=images[1]
 }
 nav.append(b)
}
nav.firstChild.click()
document.querySelector('#before').onclick=()=>{range.value=100;slide()}
document.querySelector('#after').onclick=()=>{range.value=0;slide()}
</script></html>""".replace('DATA',json.dumps(views)),encoding='utf8')
