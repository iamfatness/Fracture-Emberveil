from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
from pathlib import Path
import csv
base=Path(__file__).resolve().parent
c=Canvas('Emberveil-Playability-v013.pdf',pagesize=(612,792))
c.setTitle('Fracture / Playability review')
gold='#ffcb81';white='#f4f6ff';mint='#63e1d4';grey='#bcc9db'
def box(x,y,w,h,color):
 c.setFillColor(color);c.rect(x,792-y-h,w,h,fill=1,stroke=0)
def txt(y,s,x=42,size=11,color=white,font='Helvetica'):
 c.setFont(font,size);c.setFillColor(color);c.drawString(x,792-y,s)
def note(y,t,s):
 txt(y,t,42,14,gold,'Helvetica-Bold')
 for i,l in enumerate(simpleSplit(s,'Helvetica',11,525)):txt(y+20+15*i,l,42,11,grey)
def page(n,t):
 box(0,0,612,792,'#0d1829');box(42,36,30,3,mint)
 txt(41,'E M B E R V E I L   /   F R A C T U R E     +     0.13',84,10,gold)
 txt(92,t,42,29,white,'Times-Bold')
 txt(758,'DOMINION     /     PRIVATE PLAYTEST                                           DEC 2026      /      0'+str(n),42,10,grey)
from compare import old,new,results,score
page(1,'Can you see the fight?')
txt(119,'Basalt Court   /   6v6   /   Sera facing the ring   /   6.5 seconds into a bot match',42,11,grey)
for y,k,v in [(146,'prior','0.12'),(444,'real','0.13')]:
 txt(y,v,42,12,mint,'Helvetica-Bold')
 c.drawImage('/tmp/'+k+'60.jpg',42,792-y-273,width=472,height=265.5)
txt(737,'Same simulation time and camera rule. Characters follow their own positioning logic in each build.',42,10,grey)
c.showPage()
page(2,'How long until the next fight?')
txt(119,'Direct runs toward the ring from spawn, measured in the game simulation on both maps.',42,11,grey)
for x,h in zip([44,120,226,338,452],['Format','Diameter','Opening run','Wait for wave','Mean return*']):txt(164,h,x,11,mint,'Helvetica-Bold')
for i,(n,d,wait) in enumerate([(3,7.4,2.55),(5,9.3,2.95),(6,10.4,3.1)]):
 rows=[r for r in csv.DictReader((base/'routes.csv').open()) if int(r['format'])==n]
 def band(k):
  a=[float(r[k]) for r in rows]
  return f'{min(a):.2f}–{max(a):.2f}s'
 y=197+35*i
 if i!=1:box(40,y-20,535,32,'#192c44')
 for x,t in zip([44,120,226,338,452],[f'{n}v{n}',f'{d} m',band('opening'),f'{wait:.2f}–{wait+3:.2f}s',band('averageTotal')]):txt(y,t,x)
note(313,'*Death to first ring entry','Each range covers the nine heroes and two maps. A mean includes 1.5 seconds of wave delay, the minimum respawn wait and the measured boosted run. The direct test excludes combat and movement skills. Vael in the outer 6v6 Foundry slot averages 8.03 seconds. Check that approach first.')
note(410,'Try 5v5 on Basalt Court','Start with Dive against Poke. Take a side approach once and the center once. Can you identify who controls the ring, see the nearest opponent and find cover before pressure arrives? Record a death and inspect the recap. Press Q and choose Review round to check your travel time.')
for x,t in zip([43,123,267,415],['Format','Dive vs Brawl','Dive vs Poke','Brawl vs Poke']):txt(516,t,x,11,mint,'Helvetica-Bold')
for i,n in enumerate([3,5,6]):
 for x,t in zip([43,123,267,415],[f'{n}v{n}']+[f'{a}/128   ({a/1.28:.1f}%)' for a in results(new,n)]):txt(541+22*i,t,x)
txt(611,'First team wins. Each row combines two maps, 32 phase seeds and reversed sides.',42,10,grey)
note(650,'Keep the build private','The losing team finished under 10 in 252 of 1,152 standard bot rounds, down from 318. In 3v3 that count increased from 22 to 102. Maps, tactics and scoring changed together. Human play and hardware performance remain unverified.')
c.save()
