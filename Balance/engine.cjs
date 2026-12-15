const fs=require('node:fs')
const source=f=>fs.readFileSync(__dirname+'/'+f,'utf8')
const world=source('../Web/world.js').split('if(typeof module')[0]
module.exports=new Function(world+'\n'+source('candidate.js')+'\nreturn {match,step:fairStep,join,ray,heroes}')()
