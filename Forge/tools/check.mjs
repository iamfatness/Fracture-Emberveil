import {inspect} from '../policy.mjs'
import contract from '../contract.json' with {type:'json'}
import fs from 'node:fs'
import crypto from 'node:crypto'
import validator from 'gltf-validator'
const file=process.argv[2],data=fs.readFileSync(file),stats=inspect(data)
const {issues,info}=await validator.validateBytes(data,{maxIssues:10000})
if(issues.numErrors||issues.numWarnings||issues.truncated){console.error(issues.messages.slice(0,5));throw Error('Khronos validation failed')}
const textures=info.resources.filter(r=>r.image).map(r=>[r.image.width,r.image.height])
if(!textures.length||textures.some(d=>d.some(n=>!n||n>contract.maxTexture)))throw Error('Texture check failed')
let report={contract:contract.version,hero:contract.hero,status:'review-only',file,sha256:crypto.createHash('sha256').update(data).digest('hex'),...stats,textures,errors:issues.numErrors,warnings:issues.numWarnings}
console.log(report)
fs.mkdirSync('build',{recursive:true});fs.writeFileSync('build/report.json',JSON.stringify(report,null,2))
