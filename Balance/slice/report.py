import json
from collections import defaultdict
from statistics import mean
from pathlib import Path
from sys import argv


def metric(data):
    vals = sorted(x for x in data if x is not None)
    if not vals:
        return None
    return dict(n=len(vals), mean=round(mean(vals), 3),
                p90=vals[(9*len(vals)-1)//10])


def analyze(file):
    groups = defaultdict(list)
    matches = {}
    versions = set()
    with open(file, encoding='utf8') as source:
        for line in source:
            m = json.loads(line)
            versions.add((m['revision'], m['split']))
            key = tuple(m[k] for k in ['map','seed','a','b','variant','side'])
            if key in matches or m['side'] not in (0,1):
                raise ValueError('Invalid or duplicate row')
            matches[key] = m
            groups[m['map'],m['variant']].append(m)
    if len(versions)!=1:
        raise ValueError('Expected one engine revision and split')
    revision,split=versions.pop()
    report = dict(revision=revision,split=split,games=len(matches),maps={})
    for (arena,variant), rows in sorted(groups.items()):
        ref = []
        for r in rows:
            key=(arena,r['seed'],r['a'],r['b'])
            if (*key,variant,1-r['side']) not in matches:
                raise ValueError('Missing mirror')
            ref.append(matches[*key,'reference',r['side']])
        wins = [r for r in rows if r['winner']>=0]
        first = [r for r in wins if r['first'] in (0,1)]
        out = dict(games=len(rows),timeouts=len(rows)-len(wins),
                   westWins=sum(r['winner']==0 for r in wins),
                   firstWins=sum(r['first']==r['winner'] for r in first),firstKnown=len(first),
                   duration=metric(r['seconds'] for r in rows),
                   firstKO=metric(r['firstAt'] for r in rows))
        report['maps'].setdefault(arena,{})[variant]=out
        if variant!='reference':
            delta=[int(r['winner']==r['side'])-int(q['winner']==r['side'])
                   for r,q in zip(rows,ref) if min(r['winner'],q['winner'])>=0]
            out['treatedWinChange']=metric(delta)
            continue
        stats=[s for r in rows for s in r['stats']]
        out.update(opening=metric(s['opening'] for s in stats),
                   contact=metric(s['contactAt'] for s in stats),
                   deaths=sum(s['deaths'] for s in stats),
                   breaks=sum(sum(r['wipes']) for r in rows),
                   regroup=metric(x for r in rows for team in r['recovery'] for x in team))
        for k in ('wait','back','ring'):
            out[k]=metric(x for s in stats for x in s[k])
        out['comps']={}
        for name in ['Dive','Brawl','Poke']:
            subset=[r for r in wins if name in (r['a'],r['b'])]
            out['comps'][name]=dict(wins=sum((r['winner']==r['side'])==(r['a']==name) for r in subset),
                                    games=len(subset))
        out['heroes']={}
        for name in sorted({s['hero'] for s in stats}):
            people = [s for s in stats if s['hero']==name]
            def total(k):
                return sum(s[k] for s in people)
            out['heroes'][name]=dict(samples=len(people),
                contactsPerShot=round(total('contacts')/max(1,total('shots')),3),
                healingPerAliveMinute=round(total('healing')*3600/max(1,total('alive')),2),
                pointFraction=round(total('on')/max(1,total('alive')),3),
                elevatedFraction=round(total('high')/max(1,total('alive')),3),
                casts=total('casts'),alts=total('alts'),ults=total('ults'),overlaps=total('overlap'))
            if name=='Vael' and all('guardedTicks' in s for s in people):
                out['heroes'][name]['veilDamageTicks'] = dict(guarded=total('guardedTicks'),
                    bypassed=total('openTicks'))
    return report


if __name__=='__main__':
    print(json.dumps(analyze(Path(argv[1])),indent=2))
