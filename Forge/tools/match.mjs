import {build} from 'esbuild'
import fs from 'node:fs'
const {outputFiles}=await build({entryPoints:['match.js'],globalName:'ForgePilot',bundle:true,minify:true,write:false,legalComments:'inline'})
const bundle=outputFiles[0].text.replace('EMBED_VAEL',fs.readFileSync('generated/vael.glb').toString('base64')).replaceAll('</script','<\\/script')
let html=fs.readFileSync('../Web/Basalt-Court.html','utf8')
function patch(a,b){
 if(!html.includes(a))throw Error('Web adapter no longer matches '+a.slice(0,50))
 html=html.replace(a,()=>b)
}
patch('<script>', '<script>'+bundle+'\nlet importVael=null;const pilots=new Map();\n')
patch("online=location.protocol==='https:'","online=false")
patch('Solo with bots · Choose a hero','Offline asset test · Select Tala to view both imported Vaels')
patch(' const footprint=contact(root,0,0,1.73,1.29)',' const imported=h===0&&importVael?importVael(root):null;if(imported)body.visible=false;\n const footprint=contact(root,0,0,1.73,1.29)')
patch(' fx.visible=(q.active>0||!!q.blocking)',' if(imported)pilots.set(root,imported(q,move,fall,dt));\n fx.visible=(q.active>0||!!q.blocking)')
const entry=html.match(/if\(!url\.searchParams\.has\('classic'\)\)import\(.*$/m)[0]
patch(entry,`document.querySelectorAll('.hero').forEach(b=>b.disabled=true)
ForgePilot.load().then(factory=>{
 importVael=factory;court3=buildCourt(ForgePilot.engine)
 msg.textContent='Offline • Imported Vael • Choose Tala to see both tanks'
}).catch(e=>{console.error(e);msg.textContent='GLB unavailable • Classic renderer'}).finally(()=>document.querySelectorAll('.hero').forEach(b=>b.disabled=false))`)
fs.writeFileSync('build/Forge-Playtest.html',html)
