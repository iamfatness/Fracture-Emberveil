from pathlib import Path
from base64 import b64encode
import json
import runpy
import struct
root=Path(__file__).parent
world=(root/'world.js').read_text(encoding='utf8').split('if(typeof module')[0]
world+='\n'+(root/'wire.js').read_text(encoding='utf8')
html=(root/'index.html').read_text(encoding='utf8').replace('/*WORLD*/',world).replace('/*SCENE*/',(root/'scene.js').read_text(encoding='utf8'))
html=html.replace("h[0].toLowerCase()+'.webp",json.dumps(['data:image/webp;base64,'+b64encode((root/(n+'.webp')).read_bytes()).decode() for n in ['vael','tala','sera','korr','kael','nyra','iven','cass','iskar']])+"[i]+'")
html=html.replace('/*COURT*/',(root/'court.js').read_text(encoding='utf8'))
html=html.replace('/*CARRY*/',(root/'carry.js').read_text(encoding='utf8').split('if(typeof module')[0])
html=html.replace('/*FOCUS*/',(root/'focus.js').read_text(encoding='utf8'))
html=html.replace('/*PREDICT*/',(root/'predict.js').read_text(encoding='utf8'))
html=html.replace('/*MASTERY*/',(root/'mastery.js').read_text(encoding='utf8'))
html=html.replace('/*REPLAY*/',(root/'replay.js').read_text(encoding='utf8'))
html=html.replace('/*FEEDBACK*/',(root/'feedback.js').read_text(encoding='utf8'))
html=html.replace('/*SOUND*/',(root/'sound.js').read_text(encoding='utf8'))
html=html.replace('/*RIG*/',(root/'rig.js').read_text(encoding='utf8'))
html=html.replace('/*FACE*/',(root/'face.js').read_text(encoding='utf8')).replace('/*VAEL*/',(root/'vael.js').read_text(encoding='utf8')).replace('/*PERFORMANCE*/',(root/'performance.js').read_text(encoding='utf8')).replace('/*CAPTURES*/',(root/'vael-motion.json').read_text(encoding='utf8'))
# Reuse the native geometry at 0.1 mm precision. One colour per flat facet.
arc=runpy.run_path(str(root.parent/"Forge/pipeline/dawn_arc.py"))
packed=bytearray()
for face in arc['faces']:
    for i in face:
        x,y,z=arc['vertices'][i]
        packed.extend(struct.pack('<hhh',round(-y*10000),round(z*10000),round(-x*10000)))
    packed.extend(round(c*255) for c in arc['colors'][face[0]][:3])
html=html.replace('/*DAWN_ARC*/',b64encode(packed).decode())
for token,filename in [('REGALIAIMAGE','regalia'),('COURTATLAS','court'),('SUNIMAGE','sun'),('HEROATLAS','atlas'),('MURAL','mural'),('SKYLINE','sky')]:
 html=html.replace(token,'data:image/webp;base64,'+b64encode((root/(filename+'.webp')).read_bytes()).decode())
(root/'Basalt-Court.html').write_text(html,encoding='utf8')
(root/'worker.mjs').write_text(world+'\nconst page='+json.dumps(html)+';\n'+(root/'host.js').read_text(encoding='utf8'),encoding='utf8')
