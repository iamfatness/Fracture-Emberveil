from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
from pathlib import Path
import csv
base=Path(__file__).resolve().parent
c=Canvas('Emberveil-Balance-v010.pdf',pagesize=(612,792))
c.setTitle('Fracture / Nine-hero playtest')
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
 txt(41,'E M B E R V E I L   /   F R A C T U R E     +     0.10',84,10,gold)
 txt(92,t,42,29,white,'Times-Bold')
 txt(758,'DOMINION     /     PRIVATE PLAYTEST                                           DEC 2026      /      0'+str(n),42,10,grey)
page(1,'Poke swings from last to first')
txt(119,'Win rate of the first named team  /  400 rounds per cell  /  6,000 bot rounds total',42,11,grey)
for x,s in zip([48,204,331,459],['Scenario','Dive vs Brawl','Dive vs Poke','Brawl vs Poke']):txt(161,s,x,11,mint,'Helvetica-Bold')
for j,(name,n,label) in enumerate([('results',3,'3v3'),('results',5,'5v5'),('results',6,'6v6'),('control',5,'5v5  /  same tactics'),('spread',5,'5v5  /  aim error x2')]):
 rows=[r for r in csv.DictReader((base/(name+'.csv')).open()) if int(r['size'])==n]
 y=193+j*38
 if j%2==0:box(42,y-22,528,36,'#182a41')
 txt(y,label,48)
 for x,(a,b) in zip([204,331,459],[('Dive','Brawl'),('Dive','Poke'),('Brawl','Poke')]):
  win=sum(r['winner']==r['swap'] and r['A']==a and r['B']==b for r in rows)/4
  txt(y,f'{win:g}%',x,13,white,'Helvetica-Bold')
  box(x,y+6,92,2,'#435169');box(x,y+6,.92*win,2,gold)
note(402,'The largest warning is how often one team barely scores.','The losing team scored under 10 of 100 in 412 of 1,200 standard 3v3 rounds, 694 in 5v5 and 1,014 in 6v6. In 6v6, Poke won 784 of 800. Prioritize whether the losing side can regroup and contest after losing the opening fight.')
note(495,'Changing the bots changed the winner.','With the same 5v5 lineups, Brawl won 38.5% against Poke under normal tactics, 76.5% with both teams following Brawl tactics and 100% when both sides had double horizontal aim error under normal tactics. Test positioning and accuracy before adjusting individual hero numbers.')
note(590,'How to interpret these results','Each matchup used 100 deterministic phase seeds on Basalt Court and Foundry Steps, replayed from both sides. Bots decided ten times per second and combat advanced at 60 Hz. Every round reached 100 and team KOs matched opposing deaths. Paired rounds are correlated and the seeds vary movement and aim. These percentages cannot predict human win rates.')
txt(698,'Source data    /    Balance/roster/results.csv, control.csv, spread.csv',42,10,mint)
c.showPage()
page(2,'Run a side-swapped scrim')
txt(120,'Choose both plans, copy the room link, then pick a side and a highlighted hero.',42,11,grey)
for i,(plan,core,add,task) in enumerate([
 ('DIVE','Korr   /   Kael   /   Nyra','Tala + Sera, then Vael','Korr slows an isolated target. Kael follows while Nyra holds Life Thread for the exit.'),
 ('BRAWL','Vael   /   Cass   /   Sera','Kael + Nyra, then Iven','Vael absorbs the entry. Cass accelerates in close while Sera keeps the group in sight.'),
 ('POKE','Iven   /   Tala   /   Iskar','Cass + Sera, then Korr','Iven covers the firing lane. Tala pressures from range while Iskar keeps sight of the tank.')]):
 y=167+i*85;box(42,y-24,528,72,'#182a41')
 txt(y,plan,53,11,mint,'Helvetica-Bold');txt(y,core,123,12,white,'Helvetica-Bold');txt(y,add,358,11,gold)
 txt(y+25,task,53,10,grey)
txt(399,'Each trio lists tank, DPS and healer. Add two for 5v5 and the final tank for 6v6.',42,11,grey)
note(435,'01   /   Start with 5v5 Brawl against Poke.','Play twice on Basalt Court. Keep each group on its composition and switch West and East. Repeat with the groups trading compositions. Record score, first capture, retakes and whether players understood why they died. Keep human counts equal.')
note(524,'02   /   Change one choice at a time.','Try Dive against Poke in 3v3 and 6v6. Then replace only one same-role bot, such as Iven with Vael in 3v3 Poke. Use Tab to verify the actual lineups. Ask whether each side had a route back to the point and whether a healer had time to respond.')
note(613,'03   /   Separate frame pacing from combat rules.','Press P to record FPS and P95 frame time with GPU, resolution and graphics preset. Competitive submitted 334 draws and 85,028 triangles in the staged 6v6 scene. The live software renderer sampled 4 FPS. Consumer GPU performance and multi-state latency still need real players.')
txt(710,'WASD  move     /     F  primary     /     E  ability     /     Space  jump     /     Q  leave',42,11,mint)
c.save()
