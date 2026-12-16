from pathlib import Path
import json, hashlib
from collections import Counter
import argparse

parser=argparse.ArgumentParser(description="Verify complete side-swapped major pass against the current engine")
parser.add_argument('root',type=Path)
parser.add_argument('offset',type=int)
args=parser.parse_args()
root=args.root
if not __debug__:
    raise RuntimeError('Run without -O so checks stay enabled')
revision=hashlib.sha256((Path(__file__).resolve().parents[2]/'Web/world.js').read_bytes()).hexdigest()
used=set()
for split,count,seed0 in [('train',60,args.offset+10101),('reserve',12,args.offset+1900001)]:
 report=json.loads((root/(split+'.json')).read_text())
 assert report['revision']==revision
 seeds=set(range(seed0,seed0+37*count,37))
 assert not seeds & used
 used.update(seeds)
 required=Counter()
 names=['Dive','Brawl','Poke']
 for j,seed in enumerate(sorted(seeds)):
  for a,b in [(0,1),(1,2),(2,0)]:
   if j%2:a,b=b,a
   for level in ['Basalt','Foundry']:
    for test in ['reference','sharedTactics','noisyDps','slowDps','delaySkills','staggerUlt','tank','dps1','heal1','dps2','heal2','teamNovice']:
     for side in (0,1):
      required[seed,names[a],names[b],level,test,side]+=1
 observed=Counter()
 with (root/(split+'.jsonl')).open() as rows:
  for line in rows:
   r=json.loads(line)
   assert r['split']==split and r['revision']==revision
   observed[tuple(r[k] for k in ('seed','a','b','map','variant','side'))]+=1
   assert r['winner'] in (0,1) and r['score'][r['winner']]==100
   assert len(r['stats'])==10
   for p in r['stats']:
    if 'guardedTicks' not in p:continue  # Archived pre-directional pilots
    assert 0<=p['guardedTicks']<=p['alive'] and 0<=p['openTicks']<=p['alive']-p['guardedTicks']
    if p['hero']!='Vael':assert p['openTicks']==p['guardedTicks']==0
    if r['map']=='Foundry':assert p['openTicks']==0
 assert observed==required and report["games"]==len(required)
 print(split,report['games'],len(observed),'unique matched conditions')
 for level,variants in report['maps'].items():
  ref=variants['reference']
  print(level,ref['comps'],ref['westWins'],ref['regroup'],ref['ring'])
  print([(k,v['treatedWinChange']['mean']) for k,v in variants.items() if k!='reference'])
