from pathlib import Path
from itertools import product
from collections import Counter
import csv,statistics
root=Path(__file__).resolve().parent
for run in ['results','candidate','spread']:
 rows=list(csv.DictReader((root/(run+'.csv')).open()))
 def key(row):return tuple(row[k] for k in ['size','map','A','B','seed','swap'])
 expected=[(str(n),str(m),a,b,str(i),str(s)) for n,m,(a,b),i,s in product([3,5,6] if run=='results' else [5],[0,1],[('Dive','Brawl'),('Dive','Poke'),('Brawl','Poke')],range(100),[0,1])]
 assert Counter(map(key,rows))==Counter(expected)
 for r in rows:
  assert r['winner'] in ('0','1') and float(r['score'+r['winner']])>=100
  for side in ['0','1']:
   assert sum(int(r[k+'Kills'+side]) for k in ['Tank','DPS','Heal'])==sum(int(r[k+'Deaths'+str(1-int(side))]) for k in ['Tank','DPS','Heal'])
 print(run,len(rows),'complete rounds')
 by_key={key(r):r for r in rows}
 for n in '356':
  a=[d for d in rows if d['size']==n]
  if not a:continue
  print(n,'West wins',sum(d['winner']=='0' for d in a),'under 10',sum(min(float(d['score1']),float(d['score0']))<10 for d in a),'median duration',statistics.median(float(d['seconds']) for d in a))
  for first,last in [('Dive','Brawl'),('Dive','Poke'),('Brawl','Poke')]:
   b=[d for d in a if d['A']==first and d['B']==last]
   print(first,'vs',last,'wins by map',*[sum(d['winner']==d['swap'] and d['map']==m for d in b) for m in '01'])
