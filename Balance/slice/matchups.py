"""Summarize paired baseline outcomes and swaps conditional on the treated composition."""
import json, sys
from collections import Counter, defaultdict
from pathlib import Path

def breakdown(path):
    rows={}
    with Path(path).open(encoding='utf8') as file:
        for line in file:
            m=json.loads(line)
            if m['map']!='Basalt':continue
            key=(m['seed'],m['a'],m['b'],m['side'])
            if (key,m['variant']) in rows:raise ValueError('duplicate')
            rows[key,m['variant']]=m['winner']
    matchups=defaultdict(Counter)
    treatments=defaultdict(Counter)
    for ((seed,a,b,side),var),winner in rows.items():
        ref=rows[(seed,a,b,side),'reference']
        if min(winner,ref)<0:continue
        if var=='reference':
            matchups[' vs '.join(sorted([a,b]))][a if side==winner else b]+=1
        else:
            c=treatments[a+' '+var]
            c['pairs']+=1
            c['gained' if winner==side else 'lost']+=int(winner!=ref)
    return dict(matchups=matchups,treatments=treatments)

if __name__=='__main__':
    print(json.dumps({Path(p).stem:breakdown(p) for p in sys.argv[1:]},indent=2,sort_keys=True))
