from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
from pathlib import Path
import csv
base=Path(__file__).resolve().parent
c=Canvas('Emberveil-Counterplay-v011.pdf',pagesize=(612,792))
c.setTitle('Fracture / Counterplay review')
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
 txt(41,'E M B E R V E I L   /   F R A C T U R E     +     0.11',84,10,gold)
 txt(92,t,42,29,white,'Times-Bold')
 txt(758,'DOMINION     /     PRIVATE PLAYTEST                                           DEC 2026      /      0'+str(n),42,10,grey)
from compare import old,new,results,score
page(1,'Teams get more chances to retake')
txt(120,'Dominion   /   1,152 matched bot rounds per build   /   Basalt Court and Foundry Steps',42,11,grey)
for i,(label,a,b) in enumerate(zip(['Loser under 10','2+ control changes','Median duration'],score(old),score(new))):
 x=42+i*178
 box(x,148,170,72,'#192c44')
 txt(171,label,x+10,11,mint)
 def display(v):return f'{v/11.52:.1f}%' if i<2 else f'{v:.1f}s'
 txt(199,display(a)+'  >  '+display(b),x+10,15,white,'Helvetica-Bold')
note(253,'The matchups moved in both directions.','Each cell shows the first team’s win rate in v0.10 and v0.11 over 128 rounds. The same lineups, maps, sides and seeds were used in both builds. Hero rules and bot behavior changed together.')
for x,t in zip([50,127,284,438],['Size','Dive vs Brawl','Dive vs Poke','Brawl vs Poke']):txt(330,t,x,11,gold,'Helvetica-Bold')
for i,n in enumerate([3,5,6]):
 y=360+36*i
 if i%2==0:box(42,y-20,528,32,'#192c44')
 txt(y,f'{n}v{n}',50)
 for x,a,b in zip([127,284,438],results(old,n),results(new,n)):
  txt(y,f'{100*a/128:.1f}%  >  {100*b/128:.1f}%',x,11,white)
note(481,'6v6 became more competitive, with a clear exception.','Brawl won 62 of 128 against Poke, up from eight. Dive still lost 110 of 128 against Poke. In 3v3, Dive won 116 of 128 against Brawl. The longer median match may also mean more time stuck fighting for the same ring.')
note(576,'How much do the bots matter?','In 5v5, Dive won 39.1% against Poke. That rose to 79.7% with both teams using Brawl tactics and 82.8% with normal tactics but doubled horizontal aim error. These two controls added 768 rounds. The simulations do not predict human win rates.')
note(672,'Method','32 phase seeds per map with sides reversed. Paired trials are correlated. A control change counts when the opposite side next holds the ring alone, even briefly. All 1,920 new rounds reached 100.')
c.showPage()
page(2,'Counterplay to try with friends')
txt(120,'Choose both teams, copy the private room link, then pick heroes. Press Tab to check rosters.',42,11,grey)
note(167,'01    /    5v5 Dive vs Brawl    /    Basalt Court','Start with the highlighted picks. Korr calls the engage and Kael follows. Cass now hits the nearest enemy in her arc for full damage and the second for half. Try entering from different directions. Can Cass protect Sera without wiping the entire group?')
note(265,'02    /    6v6 Dive vs Poke    /    Foundry Steps','DPS hits reduce incoming healing by 30% for 1.25 seconds. Watch the timer above your health. Iskar can clear this penalty and slows on visible allies within 5 m with Star Blessing. Try baiting the cleanse before the second push. Iskar heals 50% more without another living allied healer within 7 m.')
note(378,'03    /    3v3 Dive vs Brawl    /    Both maps','Swap team sides and repeat, then trade compositions. If Dive keeps winning, record whether Brawl lost Sera first, missed a defensive cooldown or struggled to reach the ring after a wipe. Change one hero at a time after testing the defaults.')
note(473,'04    /    Test the range tradeoff','Tala deals full damage through 8 m, then loses 5% of base damage per meter down to a 65% floor. Iven’s bolts now travel at 32 m/s instead of 20. Can you cross a firing lane using cover, and do ranged attacks give enough warning to react?')
note(571,'05    /    Test the return to play','Respawns now arrive in waves every three seconds after a minimum wait of 2.5 seconds. Look for teammates on the countdown and use Tab to check who is alive. Record the final score, number of retakes, and whether regrouping felt worth the wait.')
note(666,'Record the hardware too','Press P to capture FPS and P95 frame time. Log graphics preset, resolution and GPU. The staged competitive 6v6 test submitted 333 draws and 85,026 triangles. Real GPU frame rates remain unverified.')
c.save()
