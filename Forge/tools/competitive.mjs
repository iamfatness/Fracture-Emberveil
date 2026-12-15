// Package the actual browser renderer for offline PC testing without a CDN.
import {build} from 'esbuild'
import fs from 'node:fs'
const {outputFiles}=await build({stdin:{contents:"export * from 'three'",resolveDir:process.cwd()},globalName:'CourtEngine',bundle:true,minify:true,write:false,legalComments:'inline'})
const bundle=outputFiles[0].text.replaceAll('</script','<\\/script')
const html=fs.readFileSync('../Web/Basalt-Court.html','utf8')
const entry=html.match(/if\(!url\.searchParams\.has\('classic'\)\)import\(.*$/m)[0]
fs.mkdirSync('build',{recursive:true})
fs.writeFileSync('build/Emberveil-Competitive-v011.html',html.replace('<script>',()=>'<script>'+bundle+'\n').replace(entry,'court3=buildCourt(CourtEngine)').replace("online=location.protocol==='https:'","online=false"))
