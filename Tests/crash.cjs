'use strict'
const assert=require('node:assert/strict')
const {match,decide,ray,heroes,crashWindow,step}=require('../Web/world')
for(const side of [0,1]){
 const sign=side?-1:1,a=side?Math.PI:0
 const w=match(5,false,[0,0]),p=w.players[side],q=w.players[1-side]
 for(const r of w.players)if(r!==p&&r!==q)r.dead=10
 p.x=-8*sign;q.x=-4*sign
 const order=()=>decide(w,w.plans,1,0,ray,heroes,0)[side]
 assert.equal(order().skill,false)
 q.x=-2*sign
 assert.equal(order().skill,true)
 assert.equal(crashWindow(w,p,a,2,ray),true)
 assert.equal(crashWindow(w,p,a,2,()=>3),false)
 p.x=-4*sign;q.x=2*sign
 assert.equal(crashWindow(w,p,a,2,ray),false)
 assert.equal(crashWindow(w,p,a,1,ray),true)
 assert.equal(crashWindow({...w,forge:true},p,a,2,ray),true)
 assert.equal(crashWindow({...w,n:6},p,a,2,ray),true)
 // A human can still use the full movement cast from the ring with no target.
 q.dead=10;p.human=true
 const inputs=[]
 inputs[side]={f:0,r:0,a,skill:true}
 step(w,inputs,1/60)
 assert.ok(Math.abs(p.x-.5*sign)<1e-6)
}
console.log('Korr bot approach, Poke sight, mirrored sides and unrestricted player movement passed')
