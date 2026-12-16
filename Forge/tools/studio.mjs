import {build} from 'esbuild'
import fs from 'node:fs'
const result=await build({entryPoints:['studio.js'],minify:true,bundle:true,write:false,legalComments:'inline'})
fs.mkdirSync('build',{recursive:true})
const html=fs.readFileSync('studio.html','utf8').replace('JS_HERE',()=>result.outputFiles[0].text.replaceAll('</script','<\\/script')).replace('GLB_HERE',fs.readFileSync('generated/vael.glb').toString('base64')).replace('ART_HERE',fs.readFileSync('assets/reference.jpg').toString('base64'))
fs.writeFileSync('build/Emberveil-Forge.html',html)
