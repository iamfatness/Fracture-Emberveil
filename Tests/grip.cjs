'use strict'
const assert=require('node:assert/strict')
const fs=require('node:fs'),os=require('node:os'),path=require('node:path')
const {execFileSync}=require('node:child_process')
const T=require('../Forge/node_modules/three')
const browser=fs.readFileSync(path.resolve(__dirname,'../Web/focus.js'),'utf8')
const native=fs.readFileSync(path.resolve(__dirname,'../Source/Fracture/VaelReview.cpp'),'utf8')
const [,y,z]=browser.match(/solarEdge\.position\.set\(0,([.\d]+),-([.\d]+)\)/)
const [,cmY,cmZ]=native.match(/Socket=Bind\.RotateVector\(FVector\(0,([.\d]+),([.\d]+)\)/)
assert.ok(Math.abs(y-cmY/100)<1e-6 && Math.abs(z-cmZ/100)<1e-6)
const dir=fs.mkdtempSync(path.join(os.tmpdir(),'vael-pose-'))
const file=path.join(dir,'Clasp.json')
try{
 execFileSync(process.execPath,[path.resolve(__dirname,'../Forge/tools/gauntlet.mjs'),file,'--rig','--hold'])
 const {frames,names}=JSON.parse(fs.readFileSync(file,'utf8'))
 assert.equal(frames.length,31)
 for(const frame of frames){
  const local=new T.Matrix4().fromArray(frame[0]).invert()
  function joint(i,k){
   return new T.Vector3().setFromMatrixPosition(new T.Matrix4().fromArray(frame[names.indexOf('Finger_'+i+'_'+k)])).applyMatrix4(local)
  }
  // Evaluate in palm space, independent of camera projection. The thumb
  // must oppose the four curled fingers throughout the pressure blend.
  const thumb=joint(0,1)
  assert.ok(thumb.z<-.045 && thumb.y>.045 && thumb.x>joint(0,0).x)
  for(let i=1;i<=4;i++){
   const middle=joint(i,1),distal=joint(i,2)
   assert.ok(distal.y<middle.y-.02 && distal.z<-.045)
   assert.ok(Math.abs(distal.x-joint(i,0).x)<.009)
   // A joint centered on the shaft will show the handle through the glove.
   const radius=Math.hypot(distal.y-Number(y),distal.z+Number(z))
   assert.ok(radius>.017 && radius<.044)
  }
 }
 console.log('PASS all 31 equipped hand poses retain thumb opposition and finger curl')
}finally{
 if(fs.existsSync(file))fs.unlinkSync(file)
 fs.rmdirSync(dir)
}
