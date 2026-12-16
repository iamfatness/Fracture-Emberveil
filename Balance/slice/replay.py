"""Aggregate opt-in local-player exports separately from bot trials."""
import json
import sys
from report import metric


def summarize(record):
    slot, frames = record['localSlot'], record['frames']
    if record['n'] != 5 or type(slot)!=int or not 0<=slot<10 or len(frames)<2:
        raise ValueError('Expected 5v5 local replay')
    hero=frames[0]['players'][slot]['h']
    prior=None
    on=alive=wait=0
    fallen=None
    returns=[]
    deaths=0
    for frame in frames:
        player=frame['players'][slot]
        if not player['human'] or player['h']!=hero:
            raise ValueError('Local slot changed controller or hero')
        if prior:
            dt=frame['time']-prior['time']
            if dt<=0:
                raise ValueError('Nonmonotonic replay')
            prev=prior['players'][slot]
            if prev['dead']:
                wait+=dt
            else:
                alive+=dt
                if prev['x']**2+prev['y']**2 < record['radius']**2:
                    on+=dt
                if player['dead']:
                    fallen=frame['time']
                    deaths+=1
            if fallen is not None and not player['dead'] and player['x']**2+player['y']**2 < record['radius']**2:
                returns.append(round(frame['time']-fallen,2))
                fallen=None
        prior=frame
    return dict(map='Foundry' if record['forge'] else 'Basalt',heroIndex=hero,
                completed=max(frames[-1]['score'])>=100,alive=round(alive,2),dead=round(wait,2),
                deaths=deaths,onPoint=round(on,2),returnSeconds=metric(returns))


if __name__=='__main__':
    for file in sys.argv[1:]:
        with open(file,encoding='utf8') as f:
            print(json.dumps(summarize(json.load(f))))
