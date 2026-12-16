'use strict'
const assert=require('node:assert/strict')
const {match,heroes,step}=require('../Web/world')
const vm=require('node:vm'),fs=require('node:fs')
const ctx=vm.createContext({$:()=>({})})
vm.runInContext(fs.readFileSync(require.resolve('../Web/replay'),'utf8'),ctx)
function position({x=0,y=0,ally,turn=0,guard=true,forge=false,trade=false,reverse=false}={}){
 const w=match(5,forge)
 for(const p of w.players){p.dead=30;p.human=true}
 const put=(id,h,x,y,hp=heroes[h][4])=>Object.assign(w.players[id],{h,x,y,dead:0,hp})
 const v=put(0,0,x,y,1),enemy=put(1,1,x+2,y)
 if(ally)put(2,2,...ally)
 if(trade)put(3,1,ally[0]+2,ally[1])
 if(reverse)w.players.reverse()
 step(w,w.players.map(p=>({a:p===v?turn:Math.PI,f:0,r:0,skill:p===v&&guard,fire:p.team===1})),1/60)
 assert.ok(v.dead&&enemy.kills)
 return v.recap.position
}
assert.deepEqual(position(),{bearing:0,lane:'down',onPoint:true,veil:'held'})
assert.equal(position({forge:true}),undefined)
assert.equal(position({guard:false}).veil,null)
assert.equal(position({ally:[-4,0]}).lane,'clear')
assert.equal(position({x:-13,ally:[12,0]}).lane,'far')
assert.equal(position({x:4,y:5,ally:[9,5]}).lane,'blocked')
assert.equal(position({x:4,y:5,ally:[9,5]}).onPoint,false)
for(const reverse of [true,false])assert.equal(position({ally:[0,-4,1],trade:true,reverse}).lane,'down')
for(const sign of [1,-1]){
 const pos=position({turn:-sign*Math.PI*2.5})
 assert.equal(pos.bearing,sign*90)
 assert.equal(pos.veil,'bypass')
 assert.ok(ctx.fallLine(pos).includes(sign>0?'right':'left'))
}
const frames=Array.from({length:40},(_,i)=>({time:i/5,score:[i,i*2],players:[
 {h:0,t:0,dead:i>=2},{h:1,t:1,dead:i>=2},{h:2,t:0,dead:i>=4},{h:4,t:1,dead:i>=28}]}))
const result=ctx.firstExchange({frames})
assert.deepEqual(JSON.parse(JSON.stringify(result)),{index:2,end:27,time:.4,seconds:5,losses:[1,0],first:[{team:0,hero:0},{team:1,hero:1}],gain:[25,50]})
assert.equal(ctx.firstExchange({frames:frames.slice(0,2)}),null)
assert.equal(ctx.firstExchange({frames:frames.slice(0,3)}).seconds,0)
console.log('PASS final position, healer geometry, simultaneous deaths, mirrored bearings and sampled exchanges')
