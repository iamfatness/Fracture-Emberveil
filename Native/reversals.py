"""Local observer response during committed changes of direction in the court drill."""
import math
from statistics import median


def reversals(lines, shifts=None):
    """Measure motion along the new direction after velocity crosses 100 cm/s.

    Require near-opposite travel at >=200 cm/s on either side of a transition.
    Compare shown and pre-adjustment positions at identical frame boundaries.
    """
    if shifts is not None and len(lines) != len(shifts):
        raise ValueError("Incomplete reversal trace")
    rows = []
    for i,line in enumerate(lines):
        t,x,y,m,n,u,v = map(float,line.split(","))
        dx = dy = 0.
        if shifts is not None:
            stamp,dx,dy = map(float,shifts[i].split(","))
            if stamp != t:
                raise ValueError("Mismatched reversal time")
        if not all(map(math.isfinite,(t,x,y,m,n,u,v,dx,dy))) or (rows and t <= rows[-1][0]):
            raise ValueError("Invalid reversal frame")
        rows.append((t,x,y,m,n,u,v,m-dx,n-dy))
    events = []
    prior = None
    for i,row in enumerate(rows):
        t,x,y,m,n,u,v,_,_ = row
        speed = math.hypot(u,v)
        if speed < 200:
            continue
        old,prior = prior,i
        if old is None or t-rows[old][0] > .25:
            continue
        a,b = u/speed,v/speed
        p,q = rows[old][5:7]
        if a*p+b*q > -.866*math.hypot(p,q):
            continue
        start = i
        while start > old+1 and a*rows[start-1][5]+b*rows[start-1][6] >= 100:
            start -= 1
        # Reject single-frame velocity spikes, teleports, hitches and truncated tails.
        end = i
        while end < len(rows) and rows[end][0]-t < .05:
            end += 1
        if end == len(rows) or any(a*r[5]+b*r[6] < 100 for r in rows[i:end+1]):
            continue
        if any(r[0]-s[0] >= .06 or math.hypot(r[1]-s[1],r[2]-s[2]) >= 40
               for s,r in zip(rows[old:end],rows[old+1:end+1])):
            continue
        event = {"transitionMs":1000*(t-rows[old][0])}
        for name,col in (("shown",3),("reference",7)):
            origin = rows[start-1]
            advance = [(a*(r[col]-origin[col])+b*(r[col+1]-origin[col+1]),r[0])
                       for r in rows[start:end+1]]
            high = slip = 0.
            for distance,_ in advance:
                high = max(high,distance)
                slip = max(slip,high-distance)
            event[name] = {"backCm":slip,
                           "responseMs":next((1000*(time-rows[start][0])
                                              for d,time in advance if d>=.5),None)}
        events.append(event)
    return events


def summary(events):
    if not events:
        return {"count":0}
    def p95(values):
        return sorted(values)[math.ceil(.95*len(values))-1] if values else None
    durations = [e["transitionMs"] for e in events]
    result = {"count":len(events),"medianTransitionMs":median(durations),"p95TransitionMs":p95(durations)}
    for name in ("shown","reference"):
        times = [e[name]["responseMs"] for e in events if e[name]["responseMs"] is not None]
        back = [e[name]["backCm"] for e in events]
        result[name] = dict(unresolved=len(events)-len(times),p95Ms=p95(times),
                            backOverHalfCm=sum(d>.5 for d in back),p95BackCm=p95(back),
                            worstBackCm=max(back))
    return result
