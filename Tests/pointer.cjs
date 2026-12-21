'use strict'
// Run the real input handlers in isolation. Never ask Windows for mouse capture.
const assert=require('node:assert/strict')
const fs=require('node:fs'),vm=require('node:vm')
const html=fs.readFileSync('Web/index.html','utf8')
const begin=html.indexOf('onkeyup=e=>keys'),end=html.indexOf('onmouseup=',begin)
assert.ok(begin>0&&end>begin)
assert.equal(html.match(/requestPointerLock/g).length,1)
let calls=0,focused=true
const c={requestPointerLock(){calls++}}
const document={hasFocus:()=>focused,pointerLockElement:null,exitPointerLock(){this.pointerLockElement=null}}
const env={c,document,w:{},keys:{},menu:{hidden:true},navigator:{webdriver:true}}
vm.runInNewContext(html.slice(begin,end),env)
const click={button:0,isTrusted:true}
c.onmousedown(click)
env.navigator.webdriver=false
env.menu.hidden=false;c.onmousedown(click)
env.menu.hidden=true;c.onmousedown({...click,isTrusted:false})
c.onmousedown({...click,button:2})
focused=false;c.onmousedown(click)
assert.equal(calls,0)
focused=true;c.onmousedown(click)
assert.equal(calls,1);assert.ok(!env.fireTap)
document.pointerLockElement=c;c.onmousedown(click)
assert.equal(env.fireTap,true)
c.onmousedown({...click,button:2})
assert.equal(env.keys.Block,1)
env.onblur();assert.equal(env.keys.Block,undefined);assert.equal(document.pointerLockElement,null)
assert.equal(env.fireTap,false)
env.keys.KeyW=1;document.onpointerlockchange()
assert.equal(env.keys.KeyW,undefined)
console.log('PASS mouse capture requires a focused human click in the game and releases on blur')
for(const folder of ['Tests','Forge/tests','Balance']){
 for(const file of fs.readdirSync(folder).filter(f=>f.endsWith('.py'))){
  const path=folder+'/'+file,src=fs.readFileSync(path,'utf8')
  if(!src.includes('.new_page('))continue
  const guard=src.indexOf("Object.defineProperty(Element.prototype,'requestPointerLock'")
  assert.ok(guard>src.indexOf('.new_page(')&&guard<src.indexOf('.goto('),path+' must disable capture before navigation')
 }
}
console.log('PASS all game browser test harnesses suppress pointer capture before navigation')
