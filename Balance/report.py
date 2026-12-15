"""Render the review from the three exported match datasets."""
from reportlab.pdfgen import canvas
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.colors import HexColor
from pathlib import Path
import csv,statistics
root=Path(__file__).resolve().parent
for face,suffix in [('I','400Regular'),('B','700Bold')]:
 pdfmetrics.registerFont(TTFont(face,'/usr/share/fonts/truetype/artifacts/inter/Inter_'+suffix+'.ttf'))
c=canvas.Canvas(str(root.parents[1]/'Emberveil-Balance-Review.pdf'),pagesize=(612,792))
c.setTitle('Emberveil • Fracture | Balance review 0.09')
navy='#101e32';aqua='#116962';gold='#f2bb6c';gray='#425568';pale='#e7eff1';coral='#9c412b';white='#ffffff'
def rect(x,y,w,h,color):
 c.setFillColor(HexColor(color));c.rect(x,792-y-h,w,h,fill=1,stroke=0)
def txt(x,y,s,z=10,f='I',color=navy):
 assert x+pdfmetrics.stringWidth(s,f,z)<=595,(s,x+pdfmetrics.stringWidth(s,f,z))
 c.setFont(f,z);c.setFillColor(HexColor(color));c.drawString(x,792-y,s)
def para(y,s,width=515,x=46,z=10.6,color=gray):
 line=''
 for word in s.split():
  if pdfmetrics.stringWidth((line+' '+word).strip(),'I',z)>width:
   txt(x,y,line,z,'I',color);y+=z*1.5;line=''
  line=(line+' '+word).strip()
 txt(x,y,line,z,'I',color)
 return y
def title(n,section,headline):
 rect(0,0,612,123,navy);rect(44,36,19,3,gold)
 txt(74,41,'EMBERVEIL   /   FRACTURE     •     0.09     /     '+section,9,'B',gold)
 txt(44,91,headline,25,'B',white)
 rect(44,750,524,1,pale);txt(44,769,'GAME DESIGN     /     15 DEC 2026     •     PRIVATE PLAYTEST',8,'B',gray)
 txt(530,769,'0'+str(n)+' / 03',8,'B',gray)
def sub(y,s):txt(44,y,s,14,'B',aqua)
def badge(y,s,t):
 rect(44,y,524,83,pale);txt(58,y+22,s,11,'B',navy)
 assert para(y+41,t,490,58,10)<=y+76
def table(y,cols,head,rows):
 rect(44,y,524,26,navy)
 for x,t in zip(cols,head):txt(x,y+17,t,9,'B',white)
 for i,row in enumerate(rows):
  yy=y+26+i*29
  if i%2==0:rect(44,yy,524,29,pale)
  for j,(x,t) in enumerate(zip(cols,row)):txt(x,yy+19,t,10,'B' if j==0 else 'I')
def read(name):return list(csv.DictReader((root/(name+'.csv')).open()))
base,trial,spread=map(read,['results','candidate','spread'])
def five(r):return [d for d in r if d['size']=='5']
def wins(rows,a,b):
 games=[d for d in rows if d['A']==a and d['B']==b]
 assert len(games)==400
 return sum(d['winner']==d['swap'] for d in games)
def fmt(n):return f'{n/4:g}%'
title(1,'BALANCE REVIEW','One roster, three tactical tests')
sub(154,'Keep 5v5 as the primary test format')
para(177,'Every team has the same heroes. Players choose a slot, and the format fixes the lineup. These tests measure how scripts use that lineup. They cannot tell us which heroes players would pick or how much they enjoyed a round.')
table(235,[55,127,252,363,474],['Format','Tank / DPS / Heal','Dive vs Brawl','Dive vs Poke','Brawl vs Poke'],[
 [n+'v'+n,role,*[fmt(wins([d for d in base if d['size']==n],a,b)) for a,b in [('Dive','Brawl'),('Dive','Poke'),('Brawl','Poke')]]] for n,role in [('3','1 / 1 / 1'),('5','1 / 2 / 2'),('6','2 / 2 / 2')]])
para(370,'Each cell shows the first plan’s win rate over 400 games across both maps. Each map used 100 aim phases, with both starting sides for every phase.',z=9.6)
sub(426,'Poke went 2,400 for 2,400 in the baseline')
para(448,'Both opposing plans rushed the same central objective. Tala could keep firing from outside the ring while Vael contested and Sera healed. This is a warning about these routes and controllers. Both maps leave the center open, and the bots rarely use the outer cover.')
sub(524,'The 5v5 scorelines deserve a closer look')
data=five(base)
for i,(count,label) in enumerate([(sum(min(float(r['score0']),float(r['score1']))<10 for r in data),'losers below 10%'),(sum(r['winner']=='0' for r in data),'west-side wins'),(sum(r['winner']==r['first'] for r in data),'first scorers won')]):
 x=44+i*178
 txt(x,561,str(count)+' / 1,200',18,'B');txt(x,578,label,9.5,'I',gray)
 rect(x,590,153,6,pale);rect(x,590,153*count/1200,6,aqua)
badge(628,'Decision for the next playtest','Test a protected entry into the backline and a second ranged angle. Keep damage and healing unchanged until people show whether the issue is access, aim, sustain or coordination.')
c.showPage()
title(2,'CONTROLLED TESTS','Aim changed the matchup')
sub(155,'5v5  /  First plan’s wins out of 400')
table(171,[56,209,336,459],['Matchup','Baseline','Same-tick trial','Double variation'],[[a+' vs '+b,*[str(wins(five(r),a,b))+'  /  400' for r in [base,trial,spread]]] for a,b in [('Dive','Brawl'),('Dive','Poke'),('Brawl','Poke')]])
para(306,'Each variant changes one thing. The trial changes tick order. Double variation doubles both teams’ horizontal aim error under the baseline rules. The full reversal for brawl against poke shows how sensitive the bots are to that assumption.')
sub(384,'What changes in the same-tick trial')
para(406,'In 0.09, reversing the player list reverses who survives two simultaneous lethal Tala hits. A sweep deals either 39 or 9.75 against a same-tick Silver Veil activation. The earlier slot acts first.')
para(469,'The offline trial moves everyone and applies defenses before selecting contacts. Direct healing resolves before damage. Both Talas trade in the duel, and the guard reduces both sweeps to 9.75. This preserves outgoing damage and cooldown values. Shared target kill credit can still depend on processing order.')
sub(562,'Why the totals are diagnostic')
para(585,'6,000 rounds ran at 60 simulation ticks per second. Controllers issued commands at 10 Hz, using player cooldowns. They share a deterministic aim pattern, do not jump or change roles and have limited routing. Seeds shift timing and aim phase. They do not represent independent human players.')
badge(651,'One more fairness check','A ten-second Tala test gave 75 casts at 60 Hz and 80 at 144 Hz when simulation followed the display. The lab runs fixed 60 Hz ticks. Cloudflare already simulates at 60 Hz. Review offline cadence before comparing devices.')
c.showPage()
title(3,'FRIENDS PLAYTEST','Give every plan a way to answer')
sub(154,'Start with one decision per role')
for i,(name,body) in enumerate([
 ('Dive   /   Choose the moment','Vael draws attention at the ring. Tala uses a side approach when Sera can see the exit. Rivals can hold mobility to peel for Sera. Watch whether Tala can threaten the backline and still escape.'),
 ('Brawl   /   Own the corner','Vael saves Veil for the push, Tala punishes entry and Sera staggers Sanctuary. Rivals can split angles or draw out Veil first. Watch for a real opening when the protection expires.'),
 ('Poke   /   Keep two angles','Vael contests while Tala and Sera maintain separate sightlines. Rivals can break one line with cover and pressure the other. Watch whether poke ever has to give up position to keep scoring.')]):
 y=181+91*i;txt(46,y,name,11,'B')
 para(y+18,body,z=10)
sub(465,'Run a paired session')
para(488,'Use 5v5 on Basalt Court. Keep the same players and roles. Play dive against poke, then swap plans. Repeat on Foundry Steps. Run the same sequence for brawl against poke. Take breaks between pairs. Record who spawned where. Live rooms assign slots automatically, so mark uncontrolled sides.')
para(566,'Ask each player privately what caused their last death, what they could have changed and whether they want another round. Note the timestamp and ability involved whenever a response felt impossible. Separate timing problems from confusion about visual cues.')
badge(640,'Proposed stop rule','If both groups independently report no usable response at the same location or ability window, reproduce that situation before expanding the roster. A small friends session can identify problems but cannot set public win-rate targets.')
c.showPage();c.save()
