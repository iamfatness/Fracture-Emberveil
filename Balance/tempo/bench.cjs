const {match,step,heroes,ray,decide,tactics}=require('../../Web/world')
const [pairs=100,worker=0,stride=1]=process.argv.slice(2).map(Number)
function game(n,map,A,B,seed,swap){
 const plans=swap?[B,A]:[A,B],w=match(n,!!map,plans)
 const stats=w.players.map(p=>{p.human=true;return {deaths:0,point:0}})
 let first=-1,owner=-1,flips=0,contested=0,inputs
 const limit=60*720
 for(let tick=0;tick<limit&&w.win<0;tick++){
  if(tick%6===0)inputs=decide(w,process.env.CONTROL?[1,1]:plans,seed,Math.floor(tick/6),ray,heroes,Number(process.env.SPREAD||1))
  step(w,inputs,1/60)
  if(w.zone===3)contested++
  if(w.zone===1||w.zone===2){
   const side=w.zone-1
   if(first<0)first=side
   if(owner>=0&&owner!==side)flips++
   owner=side
  }
  for(let j=0;j<w.players.length;j++){
   const p=w.players[j]
   if(p.dead&&!stats[j].dead)stats[j].deaths++
   stats[j].dead=!!p.dead
   if(!p.dead&&p.x*p.x+p.y*p.y<w.radius*w.radius)stats[j].point++
  }
 }
 const row=[n,map,tactics[A],tactics[B],seed,swap,w.win,first,flips,w.time.toFixed(2),(contested/60).toFixed(2),...w.score.map(x=>x.toFixed(2))]
 for(let team=0;team<2;team++)for(let h=0;h<3;h++){
  let kills=0,heal=0,deaths=0,point=0
  w.players.forEach((p,i)=>{if(p.team===team&&p.h%3===h){kills+=p.kills;heal+=p.heal;deaths+=stats[i].deaths;point+=stats[i].point}})
  row.push(kills,deaths,Math.round(heal),(point/60).toFixed(1))
 }
 console.log(row.join(','))
}
for(let seed=worker;seed<pairs;seed+=stride)for(let n of (process.env.SIX?[6]:process.env.FIVE?[5]:[5,3,6]))for(let m of [0,1])
 for(const [a,b] of [[0,1],[0,2],[1,2]])for(let s=0;s<2;s++)game(n,m,a,b,seed+24,s)
