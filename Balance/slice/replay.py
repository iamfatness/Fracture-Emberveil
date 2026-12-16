"""Summarize sampled, local 5v5 exports. Never echo room or player identifiers."""
import json
import sys
from math import isfinite
from report import metric

HEROES = ('Vael', 'Tala', 'Sera', 'Korr', 'Kael', 'Nyra', 'Iven', 'Cass', 'Iskar')
PLANS = ('Dive', 'Brawl', 'Poke')


def summarize(record):
    slot, frames = record['localSlot'], record['frames']
    if record['n'] != 5 or type(slot)!=int or not 0<=slot<10 or len(frames)<2:
        raise ValueError('Expected 5v5 local replay')
    local=frames[0]['players'][slot]
    hero=local['h']
    if type(hero)!=int or not 0<=hero<len(HEROES):
        raise ValueError('Unknown hero')
    side=local.get('t',slot%2)
    if type(side)!=int or side not in (0,1):
        raise ValueError('Unknown side')
    plans=record.get('plans') or []
    if plans and (len(plans)!=2 or any(type(x)!=int or x not in range(3) for x in plans)):
        raise ValueError('Unknown plan')
    prior=None
    on=alive=wait=high=0
    fallen=fight=spawn=None
    returns,contacts,respawns,runs,acks,gaps=[],[],[],[],[],[]
    deaths=missed=0
    for frame in frames:
        player=frame['players'][slot]
        if not player['human'] or player['h']!=hero or player.get('t',side)!=side:
            raise ValueError('Local slot changed controller, team or hero')
        ack=frame.get('ackMs')
        if record.get('online') and type(ack)==int and ack>0:
            acks.append(ack)
        now=frame['time']
        if prior:
            dt=now-prior['time']
            if dt<=0 or not isfinite(dt):
                raise ValueError('Nonmonotonic replay')
            gaps.append(round(dt,2))
            prev=prior['players'][slot]
            if prev['dead']:
                wait+=dt
                if not player['dead'] and fallen is not None:
                    spawn=now
                    respawns.append(round(now-fallen,2))
            else:
                alive+=dt
                if prev.get('high'):
                    high+=dt
                if prev['x']**2+prev['y']**2 < record['radius']**2:
                    on+=dt
                if fight is not None and frame.get('interactions',0)>prior.get('interactions',0):
                    contacts.append(round(now-fight,2))
                    fight=None
                if player['dead']:
                    missed+=int(fallen is not None)
                    fallen=fight=now
                    deaths+=1
            if fallen is not None and not player['dead'] and player['x']**2+player['y']**2 < record['radius']**2:
                returns.append(round(now-fallen,2))
                runs.append(round(now-spawn,2))
                fallen=None
        prior=frame
    score=frames[-1]['score']
    completed=max(score)>=100
    roster=[[HEROES[p['h']] for p in frames[-1]['players'] if p.get('t')==team]
            for team in (side,1-side)]
    return dict(map='Foundry' if record['forge'] else 'Basalt',heroIndex=hero,hero=HEROES[hero],
                side='East' if side else 'West',plans=[PLANS[plans[t]] for t in (side,1-side)] if plans else None,
                finalRosters=roster,controllerCount=metric(sum(p['human'] for p in f['players']) for f in frames),
                completed=completed,victory=score[side]>=100 if completed else None,
                startSeconds=round(frames[0]['time'],2),maxSampleGap=max(gaps),
                alive=round(alive,2),dead=round(wait,2),elevated=round(high,2),
                deaths=deaths,onPoint=round(on,2),returnSeconds=metric(returns),
                missedReturns=missed,censoredReturns=int(fallen is not None),respawnSeconds=metric(respawns),
                runSeconds=metric(runs),deathToContactSeconds=metric(contacts),ackMs=metric(acks))


if __name__=='__main__':
    for file in sys.argv[1:]:
        with open(file,encoding='utf8') as f:
            print(json.dumps(summarize(json.load(f))))
