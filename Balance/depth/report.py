from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
from pathlib import Path
import csv
base=Path(__file__).resolve().parent
c=Canvas('Emberveil-Playtest-v012.pdf',pagesize=(612,792))
c.setTitle('Fracture / Hero field guide')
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
 txt(41,'E M B E R V E I L   /   F R A C T U R E     +     0.12',84,10,gold)
 txt(92,t,42,29,white,'Times-Bold')
 txt(758,'DOMINION     /     PRIVATE PLAYTEST                                           DEC 2026      /      0'+str(n),42,10,grey)
from compare import old,new,results,score
import json,subprocess
world=base.parents[1]/'Web/world.js'
heroes,kits=json.loads(subprocess.check_output(['node','-e',f"const w=require('{world}');console.log(JSON.stringify([w.heroes,w.kits]))"]))
page(1,'Nine heroes, three ways to engage')
txt(118,'E   signature       R   secondary       X   ultimate       Tab   kit and teams       Q   leave',42,11,mint)
for i,h in enumerate([3,4,5,0,7,2,6,1,8]):
 y=150+i*64
 k=kits[h]
 if i%2==0:box(38,y-16,536,61,'#192c44')
 txt(y,heroes[h][0]+'   /   '+['Dive','Brawl','Poke'][i//3],46,11,gold,'Helvetica-Bold')
 txt(y,k[5],168,10,white)
 txt(y+18,f'R    {k[0]}   ({k[1]}s CD)',46,10,mint)
 txt(y+18,k[6],168,10,grey)
 txt(y+34,f'X    {k[3]}   ({k[4]}s)',46,10,mint)
 txt(y+34,k[7],168,10,grey)
txt(727,'Charge builds while alive. Switching heroes resets charge. A gold ring marks an ultimate in replay.',42,10,grey)
c.showPage()
page(2,'What the bot matches tell us')
txt(119,'The first team’s win rate by format    /    v0.11 to v0.12    /    128 paired-side rounds per cell',42,11,grey)
for x,s in zip([50,116,274,428],['Size','Dive vs Brawl','Dive vs Poke','Brawl vs Poke']):txt(162,s,x,11,mint,'Helvetica-Bold')
for i,n in enumerate([3,5,6]):
 y=194+i*40
 if i%2==0:box(42,y-22,528,36,'#192c44')
 txt(y,f'{n}v{n}',50)
 for x,a,b in zip([116,274,428],results(old,n),results(new,n)):
  txt(y,f'{a/1.28:.1f}% to {b/1.28:.1f}%',x,11,white)
note(329,'More contested rounds, longer games','Across 1,152 standard rounds per version, the losing team finished below 10 points in 318 rounds, down from 374. Control changed hands at least twice in 898 rounds, up from 874. Median duration rose from 96.5 to 104.1 seconds. A control change can be brief.')
note(416,'First test   /   5v5 Dive against Poke','Play Basalt Court twice, reversing sides. Coordinate Korr’s Fault Line with Kael’s Nightfall. Try to bait Whiteout before committing. In the replay, check whether the healer could see the fight and whether the backline had time to reposition. Dive won just 28 of 128 simulations.')
note(510,'Second test   /   3v3 Brawl against Poke','Brawl won 116 of 128. Try the outer stairs on Foundry Steps with Tala. Test whether high ground lets her pressure Cass before the ring fight. Swap sides and compare results. Press P to note performance on your hardware.')
note(598,'Review round   /   local tactical playback','After leaving or finishing, select Review round. Scrub to a fight and compare the KO, healing and cast totals. Export JSON before starting another match. Playback samples the local client at up to five frames per second and may miss short events.')
note(687,'Method','32 phase seeds per map and both sides. Two additional 384-round 5v5 controls vary tactics or aim. The trials are correlated. Multiple rules changed together and human win rates remain unknown.')
c.save()
