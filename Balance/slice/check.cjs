const assert=require('node:assert/strict')
const {game,jobs,variants}=require('./run.cjs')
const training=jobs(60,'full','train')
const holdout=jobs(12,'full','holdout')
assert.equal(2*(training.length+holdout.length),10368)
const used=new Set(training.map(j=>j.seed))
assert.ok(!holdout.some(j=>used.has(j.seed)))
assert.equal(new Set(training.map(j=>JSON.stringify(j))).size,training.length)
const check=jobs(1,'pilot','train')[0]
const result=game(check,0)
assert.deepEqual(game(check,0),result)
for(const [index,variant] of variants.slice(6,11).entries()){
  const r=game({...check,variant},1)
  const team=r.stats.filter(s=>s.team===1)
  assert.equal(new Set(team.map(s=>s.hero)).size,5)
  assert.deepEqual(team.filter(s=>s.hero!==result.stats[s.slot*2].hero).map(s=>s.slot),[index])
  for(const p of r.stats){
    assert.ok(p.wait.length<=p.deaths && p.back.length<=p.wait.length && p.ring.length<=p.wait.length)
    assert.ok(p.on<=p.alive)
  }
}
console.log('Seed partition, deterministic replay, substitutions and timing invariants passed')
for(const side of [0,1]){
  const r=game({...check,tanks:[6,3]},side)
  assert.equal(r.stats[side].hero,'Iven')
  assert.equal(r.stats[1-side].hero,'Korr')
  for(const p of r.stats.slice(2))
    assert.equal(p.hero,result.stats[2*p.slot+(p.team^side)].hero)
}
