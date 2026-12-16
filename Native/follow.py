"""Estimate teammate position error on a shared-clock dedicated court capture."""
import argparse
from bisect import bisect_left
from collections import defaultdict
import json
import math
from pathlib import Path
from statistics import median

from court_load import group


def errors(gap,velocity,actual,seconds):
    """Compare the observed and projected center against the same server sample."""
    if not all(map(math.isfinite,(*gap,*velocity,*actual,seconds))) or not 0<=seconds<=.065:
        raise ValueError("Invalid position, velocity or projection horizon")
    distance=math.hypot(*gap)
    speed=math.hypot(*velocity)
    if not (0<distance<135 and speed>=100):
        return None
    dt=min(seconds,18/speed)
    offset=tuple(v*dt for v in velocity)
    radial=sum(x*v for x,v in zip(gap,velocity))/distance
    kind="opening" if radial>100 else "closing" if radial<-100 else "crossing"
    return kind,math.hypot(*actual),math.dist(offset,actual)


def measure(root,server,delay):
    report=json.loads((root/"court.json").read_text())
    if report["listen"] or root.name!=server.name or root.resolve()==server.resolve():
        raise ValueError("Use matching dedicated session directories")
    stem=server/str(report["server"])
    ticks=list(map(float,stem.with_suffix(".ticks").read_text().splitlines()))
    if not ticks or not all(map(math.isfinite,ticks)) or any(a>=b for a,b in zip(ticks,ticks[1:])):
        raise ValueError("Invalid authority clock")
    moves={}
    for player,lines in group(stem.with_suffix(".moves")).items():
        moves[player]={}
        for line in lines:
            index,_,_,x,y,speed,*_=line.split(",")
            if not 0<=int(index)<len(ticks) or int(index) in moves[player]:
                raise ValueError("Invalid move index")
            moves[player][int(index)]=(float(x),float(y),float(speed))
    teams={key:int(trace[0].split(",")[1]) for key,trace in group(stem.with_suffix(".motion")).items()}
    if set(teams)!=set(moves):
        raise ValueError("Mismatched player identities")
    samples=defaultdict(list)
    for seat,c in report["clients"].items():
        stem=root/str(report[seat])
        ids=list(map(int,stem.with_suffix(".frameids").read_text().splitlines()))
        if not ids or len(ids)!=len(stem.with_suffix(".frames").read_text().splitlines()):
            raise ValueError("Incomplete client frames")
        eyes={}
        for row in stem.with_suffix(".eye").read_text().splitlines():
            frame,x,y,*_=row.split(",")
            if int(frame) in eyes or not ids[0]<=int(frame)<=ids[-1]:
                raise ValueError("Unmatched owner frame")
            eyes[int(frame)]=(float(x),float(y))
        seconds=min(c["medianPingMs"]*.001,.065) if c["medianPingMs"]>=20 else 0.
        visuals=group(stem.with_suffix(".visual"))
        if set(visuals)!=set(teams)-{c["id"]}:
            raise ValueError("Incomplete proxy roster")
        for player,rows in visuals.items():
            if teams[player]!=teams[c["id"]]:
                continue
            if len(rows)!=len(ids) or any(a+1!=b for a,b in zip(ids,ids[1:])):
                raise ValueError("Unaligned teammate frames")
            for frame,row in zip(ids,rows):
                if frame not in eyes:
                    continue
                t,x,y,_,_,vx,vy=map(float,row.split(","))
                ox,oy=eyes[frame]
                if not all(map(math.isfinite,(t,x,y,vx,vy,ox,oy))):
                    raise ValueError("Invalid proxy sample")
                if math.hypot(x-ox,y-oy)>=135 or math.hypot(vx,vy)<100:
                    continue
                target=t+delay*.001
                i=bisect_left(ticks,target)
                if i==0 or i==len(ticks):
                    continue
                j=i if ticks[i]-target<target-ticks[i-1] else i-1
                if abs(ticks[j]-target)>.012 or j not in moves[player]:
                    continue
                ax,ay,_=moves[player][j]
                result=errors((x-ox,y-oy),(vx,vy),(ax-x,ay-y),seconds)
                if result:
                    category,raw,lead=result
                    samples[category].append((raw,lead))
    if not samples:
        raise ValueError("No aligned moving teammates")
    summary={}
    for category,rows in samples.items():
        raw,lead=zip(*rows)
        p99=math.ceil(.99*len(rows))-1
        summary[category]=dict(samples=len(rows),rawMedian=median(raw),leadMedian=median(lead),
                               rawP99=sorted(raw)[p99],leadP99=sorted(lead)[p99],
                               closer=sum(a>b for a,b in rows)/len(rows))
    return summary


def camera_rates(report):
    coverage=report["cameraSpacing"]
    if coverage["explicit"]!=len(report["clients"]) or coverage["groups"]["unknown"]["intervals"]:
        raise ValueError("Incomplete frame alignment")
    near=[coverage["groups"][k] for k in ("ally","both")]
    total=sum(c["view"]["intervals"] for c in report["clients"].values())
    counts={key:sum(c["view"]["eye"][key] for c in report["clients"].values())
            for key in ("above5Cm","above10Cm")}
    exposure=sum(g["intervals"] for g in near)
    if not 0<=exposure<=total or not total:
        raise ValueError("Invalid exposure")
    jumps=sum(g["above10Cm"] for g in near)
    return dict(intervals=total,**counts,nearAlly=exposure,nearAbove10Cm=jumps,
                above5Per10k=10000*counts["above5Cm"]/total,
                above10Per10k=10000*counts["above10Cm"]/total,
                nearAbove10Per10k=10000*jumps/exposure if exposure else None)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("client",type=Path)
    parser.add_argument("authority",type=Path)
    parser.add_argument("--delay-ms",type=int,default=40,choices=range(101),metavar="0..100")
    args=parser.parse_args()
    report=json.loads((args.client/"court.json").read_text())
    print(json.dumps(dict(result=report["result"],camera=camera_rates(report),
                          position=measure(args.client,args.authority,args.delay_ms)),indent=2))
