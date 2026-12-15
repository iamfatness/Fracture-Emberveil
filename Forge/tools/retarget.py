import numpy as np,glob
from scipy.spatial.transform import Rotation as R
def frames(path):
 s=open(path).read();b=s.split('MOTION')[0]; names=[];parent={};offset={};stack=[]
 for line in b.splitlines():
  f=line.strip().split()
  if not f:continue
  if f[0] in ('JOINT','ROOT'):name=f[1];names.append(name)
  if f[0]=='End':name=''
  if f[0]=='{':
   if name:parent[name]=stack[-1] if stack else None
   stack.append(name)
  if f[0]=='}':stack.pop()
  if f[0]=='OFFSET' and stack[-1]:offset[stack[-1]]=np.array(f[1:],float)
 data=np.array([l.split() for l in s.split('Frame Time:')[1].splitlines()[1:] if l.strip()],float)
 pos={};rot={}
 for i,n in enumerate(names):
  p=parent[n];q=R.from_euler('ZYX',data[:,3+i*3:6+i*3],degrees=True)
  pos[n]=data[:,:3] if not p else pos[p]+rot[p].apply(offset[n])
  rot[n]=q if not p else rot[p]*q
 return pos,rot
from pathlib import Path
import json,hashlib
from scipy.ndimage import gaussian_filter1d
root=Path(__file__).resolve().parents[1]
# BVH frames sampled at 120 Hz. Ignore the reference pose at index zero.
cuts={'idle':('111_28',170,650),'walk':('02_01',101,234),'run':('02_03',56,146),'jump':('02_04',98,206),'sweep':('02_05',688,768)}
tracks={}
for name,(source,a,b) in cuts.items():
 path=root/'motion'/(source+'.bvh')
 p,r=frames(path)
 def unit(v):return v/np.maximum(np.linalg.norm(v,axis=1)[:,None],.0001)
 def angle(v):return np.arctan2(-v[:,2],-v[:,1])
 right=unit(p['LeftUpLeg']-p['RightUpLeg'])
 yaw=np.arctan2(-right[:,2],right[:,0])
 theta=np.median(yaw[a:b])
 def align(v):return R.from_euler('y',-theta).apply(v)
 def across(x):
  v=align(p['Left'+x]-p['Right'+x])
  return np.arctan2(-v[:,2],v[:,0])
 def height(x):return (x-np.median(x[a:b]))*.05
 trunk=align(p['Neck']-p['Hips'])
 cols=[height(p['Hips'][:,1]),across('UpLeg'),across('Arm'),np.arctan2(trunk[:,2],trunk[:,1]),np.arctan2(-trunk[:,0],trunk[:,1])]
 for side in ['Right','Left']:
  def diff(x,y):return unit(align(p[side+x]-p[side+y]))
  thigh,calf=diff('Leg','UpLeg'),diff('Foot','Leg')
  upper,lower=diff('ForeArm','Arm'),diff('Hand','ForeArm')
  def bend(x,y):return np.arccos(np.clip(np.sum(x*y,axis=1),-1,1))
  cols.extend([angle(thigh),bend(thigh,calf),np.arcsin(thigh[:,0]),angle(upper),bend(upper,lower)])
 data=gaussian_filter1d(np.array(cols).T[a:b+1],1.55,axis=0)
 if name in ['idle','walk','run']:
  # Remove drift across a loop without altering contact order.
  data-=np.linspace(-.5,.5,len(data))[:,None]*(data[-1]-data[0])
 ids=np.round(np.linspace(0,b-a,round((b-a)/4)+1)).astype(int)
 tracks[name]={'source':source,'first':a,'last':b,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'samples':np.round(data[ids]*1000).astype(int).tolist()}
 print(name,len(ids),np.round(data.min(axis=0),2),np.round(data.max(axis=0),2))
(root.parent/'Web'/'vael-motion.json').write_text(json.dumps(tracks,separators=(',',':')))
