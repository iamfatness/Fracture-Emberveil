// Wire version 1 keeps every snapshot independent. Never reorder these fields.
// Rare fields and additions travel as a keyed object after the fixed columns.
const columnsV1='home uid team slot h charge alts ults kills heal shot contact hurt recap vx vz wind land x y a hp lift vy pitch jumping slow pressure secondary altCd ult boost guard exposed weak clean dead cd active delay flash hit'.split(' ')
const knownV1=new Set(columnsV1)
function encodeWorld(world,compact){
 let data=world
 if(compact){
  const players=world.players.map(p=>{
   const row=columnsV1.map(k=>p[k])
   let extra
   for(const k in p)if(!knownV1.has(k))(extra??={})[k]=p[k]
   if(extra)row.push(extra)
   return row
  })
  data={...world,players,wire:1}
 }
 return JSON.stringify(data,(k,v)=>typeof v==='number'?Math.round(v*1000)/1000:v)
}
function decodeWorld(world){
 if(world.wire!==1)return world
 delete world.wire
 world.players=world.players.map(row=>{
  const p={}
  for(let i=0;i<columnsV1.length;i++)p[columnsV1[i]]=row[i]
  return Object.assign(p,row[columnsV1.length])
 })
 return world
}
