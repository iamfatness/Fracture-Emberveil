// Playwright test only. Preserve WebSocket ordering and inject variable delay
// at both client boundaries. Hold incoming messages for a short interruption.
window.net={pause:false,held:[],resume(){
 this.pause=false
 for(const deliver of this.held.splice(0))deliver()
}}
function delayedChannel(){
 let next=0,index=0
 return deliver=>{
  const now=performance.now()
  next=Math.max(next+1,now+[48,40,59,45,54][index++%5])
  setTimeout(deliver,next-now)
 }
}
window.WebSocket=class extends WebSocket{
 incoming=delayedChannel()
 outgoing=delayedChannel()
 send(data){
  this.outgoing(()=>{if(this.readyState===1)super.send(data)})
 }
 set onmessage(handler){
  super.onmessage=e=>this.incoming(()=>{
   const deliver=()=>{if(this.readyState===1)handler.call(this,e)}
   if(net.pause)net.held.push(deliver)
   else deliver()
  })
 }
}
