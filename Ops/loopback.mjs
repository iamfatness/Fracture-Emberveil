/** Local TLS fixture. No production credentials, remote bindings, or public listener. */
import {Miniflare,convertV4MiniflareOptions} from 'miniflare'
import {readFileSync} from 'node:fs'
import {createInterface} from 'node:readline'
import {fileURLToPath} from 'node:url'
const input=createInterface({input:process.stdin})
const lines=input[Symbol.asyncIterator]()
const invite=(await lines.next()).value
if(!/^[a-f0-9]{64}$/.test(invite))throw Error('Missing ephemeral test token')
const mf=new Miniflare(convertV4MiniflareOptions({host:'127.0.0.1',https:true,port:0,
 workers:[{name:'slice',modules:true,script:readFileSync(fileURLToPath(new URL('../Web/worker.mjs',import.meta.url)),'utf8'),
 compatibilityDate:JSON.parse(readFileSync(new URL('./wrangler.jsonc',import.meta.url),'utf8')).env.production.compatibility_date,durableObjects:{COURT:{className:'Court',useSQLite:true}},bindings:{INVITE:invite}}]}))
try{
 const url=await mf.ready
 if(url.protocol!=='https:'||url.hostname!=='127.0.0.1')throw Error('Local fixture requires loopback HTTPS')
 console.log(url.origin)
 await lines.next()
}finally{await mf.dispose()}
