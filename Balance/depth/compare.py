import csv,statistics
from pathlib import Path
root=Path(__file__).resolve().parent
def load(folder):
 return [d for d in csv.DictReader((folder/'results.csv').open()) if 24<=int(d['seed'])<56]
old,new=load(root.parent/'counterplay'),load(root)
def key(d):return tuple(d[k] for k in ('size','map','seed','A','B','swap'))
assert sorted(map(key,new))==sorted(map(key,old))
def score(rows):
 return (sum(min(float(d['score0']),float(d['score1']))<10 for d in rows),sum(int(d['flips'])>=2 for d in rows),round(statistics.median(float(d['seconds']) for d in rows),1))
def results(rows,n):
 return [sum(d['winner']==d['swap'] for d in rows if d['size']==str(n) and (d['A'],d['B'])==pair) for pair in [('Dive','Brawl'),('Dive','Poke'),('Brawl','Poke')]]
if __name__=='__main__':
 for rows in [old,new]:
  print(len(rows),'under 10, two or more changes of control, median seconds',score(rows))
  for n in [3,5,6]:print(n,results(rows,n),score([d for d in rows if int(d['size'])==n]))
