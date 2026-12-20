const assert=require('node:assert/strict')
const vm=require('node:vm')
const fs=require('node:fs')
const {match,join,floorAt,heroes,comps}=require('../Web/world')
const world=match(5,false,[0,1])
const id=join(world,0,1)
const ui={}
const context=vm.createContext({world,id,heroes,comps,floorAt,online:true,ackMs:999,$:key=>ui[key]??={}})
vm.runInContext(fs.readFileSync(require.resolve('../Web/replay.js'),'utf8'),context)
const local=world.players[id]
const frames=[[0,12],[1,12],[0,12],[1,11],[0,12],[0,0],[1,0]]
for(const [i,[dead,x]] of frames.entries()){
  world.tick=60*i
  world.time=i
  Object.assign(local,{dead,x,y:0,contact:i>=5?1:0,hurt:i>=3?1:0})
  if(i) context.ackMs=i*10
  vm.runInContext('capture(world)',context)
}
const report=vm.runInContext('analyze(tape)',context)
assert.equal(report.ackSamples,6)
assert.equal(report.ackP90Ms,60)
assert.equal(report.completedReturns,1)
assert.equal(report.missedReturns,1)
assert.equal(report.censoredReturns,1)
assert.equal(report.meanDeathToContact,2)
assert.equal(report.meanDeathToRing,2)
assert.equal(report.meanRun,1)
assert.equal(report.meanRespawn,1)
assert.equal(report.deaths[2].status,'recording ended')
assert.equal(report.team,1)
world.score[1]=100
world.tick+=3
world.time+=.05
vm.runInContext('capture(world,true)',context)
assert.equal(vm.runInContext('analyze(tape).deaths.at(-1).status',context),'round ended')
assert.equal(vm.runInContext('online=false;tape=null;capture(world);analyze(tape).ackP90Ms',context),null)
console.log('PASS sampled death outcomes, server echoes and offline privacy')
const metrics=vm.runInContext('playtestNetwork()',context)
metrics.receive(10,60,null)
metrics.receive(10,90,.125)
metrics.receive(60,160,.375)
const net=metrics.report()
assert.equal(net.inputAckMs.samples,2)
assert.equal(net.inputAckMs.p95,100)
assert.equal(net.snapshotGapMs.max,70)
assert.equal(net.correctionMeters.p50,.125)
assert.equal(vm.runInContext('playtestNetwork().report().inputAckMs',context),null)
world.players[0].heal=123.7
world.contestedTicks=180
world.tiedTicks=60
world.tick+=12
vm.runInContext('capture(world)',context)
assert.equal(context.world.players[0].heal,123.7)
assert.equal(vm.runInContext('tape.teams[0].healing',context),124)
assert.equal(vm.runInContext('tape.objective.majoritySeconds',context),2)
