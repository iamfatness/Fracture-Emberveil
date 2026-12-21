"""Render the actual in-game cast mix offline in Chromium and check stereo, mute and headroom."""
import array,base64,math,wave
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
out=root/'output'
out.mkdir(exist_ok=True)
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(offline=True)
    page.add_init_script("Object.defineProperty(Element.prototype,'requestPointerLock',{value:async()=>{},configurable:false})")
    page.goto((root/'Forge/build/Emberveil-Competitive-v014.html').as_uri())
    def render(ids,pan=0,quiet=False):
        encoded=page.evaluate("""async ([ids,pan,quiet])=>{
          muted=false
          audioCtx=new OfflineAudioContext(2,28800,48000)
          prepareSound(audioCtx)
          if(quiet)toggleSound()
          for(const h of ids){
            if(typeof h==='number')castSound(h,1,pan)
            else if(typeof h==='string')ringSound(h)
            else abilitySound(h[0],h[1],1,pan)
          }
          const result=await audioCtx.startRendering()
          const left=result.getChannelData(0),right=result.getChannelData(1)
          const pcm=new Int16Array(left.length*2)
          for(let i=0;i<left.length;i++){
            for(const [j,x] of [[0,left[i]],[1,right[i]]]){
              if(!Number.isFinite(x)||Math.abs(x)>=.99)throw Error('Invalid mix sample '+x)
              pcm[i*2+j]=Math.round(x*32767)
            }
          }
          const bytes=new Uint8Array(pcm.buffer)
          let raw=''
          for(let i=0;i<bytes.length;i+=8192)raw+=String.fromCharCode(...bytes.subarray(i,i+8192))
          return btoa(raw)
        }""",[ids,pan,quiet])
        return base64.b64decode(encoded)
    def rms(pcm):
        vals=array.array('h',pcm)
        return [round(math.sqrt(sum(x*x for x in vals[i::2])/(len(vals)/2))) for i in [0,1]]
    casts=[render([i]) for i in range(9)]
    assert len(set(casts))==9 and all(min(rms(c))>120 for c in casts)
    cues=[render([[h,key]]) for h in range(9) for key in ('E','R','wind','X')]
    cues+=[render([key]) for key in ('empty','hold','lost','tie','edge','behind','victory','defeat')]
    assert len(set(cues+casts))==53 and all(min(rms(c))>40 for c in cues)
    assert rms(render([[1,'E'],'hold'],quiet=True))==[0,0]
    print('PASS 36 ability and 8 objective cues')
    with wave.open(str(out/'court-audition.wav'),'wb') as stream:
        stream.setparams((2,2,48000,0,'NONE',''))
        for pcm in cues:stream.writeframes(pcm)
    assert render([1])==casts[1]
    assert rms(render([0],quiet=True))==[0,0]
    left,right=render([6],-1),render([6],1)
    assert rms(left)[0]>100 and rms(left)[1]==rms(right)[0]==0 and rms(right)[1]>100
    combined=render(list(range(9))+[3,5,7])
    print('PASS nine unique casts, left/right pan, muted output, 12 simultaneous casts',rms(combined))
    with wave.open(str(out/'cast-audition.wav'),'wb') as stream:
        stream.setparams((2,2,48000,0,'NONE',''))
        for pcm in casts+[left,right,combined]:stream.writeframes(pcm)
    browser.close()
