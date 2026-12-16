"""Compare motion by direction in the fixed 240 cm/s packaged shuttle."""
import argparse
import math
from pathlib import Path
import re
from capture import plant_motion, check_steps, check_plant


def support_motion(text):
    """Check consecutive authored stance frames against the final world ankle."""
    positions = {}
    for line in re.findall(r"Court plant ([^\r\n]+)",text):
        frame,foot,z,_,_,x,y,dz,*_ = map(float,line.split())
        positions[frame,foot] = x,y,z+dz
    previous = {}
    drift = [[],[]]
    samples = 0
    for line in re.findall(r"Court support ([^\r\n]+)",text):
        frame,foot,down,x,y,z = map(float,line.split())
        if (foot not in (0,1) or down not in (0,1) or not frame.is_integer() or
                not all(map(math.isfinite,(x,y,z))) or (frame,foot) not in positions or
                math.dist((x,y,z),positions[frame,foot])>.001):
            raise ValueError("Inconsistent support trace")
        if down and abs(z-10)>1:
            raise ValueError("Ankle missed stance height")
        if foot in previous:
            last,loaded,u,v = previous[foot]
            if frame<=last:
                raise ValueError("Repeated support frame")
            if last+1==frame and down and loaded:
                drift[int(foot)].append(math.hypot(x-u,y-v))
        previous[foot] = frame,down,x,y
        samples += 1
    if min(map(len,drift))<25:
        raise ValueError("Insufficient loaded intervals on both legs")
    values=sorted(drift[0]+drift[1])
    return dict(samples=samples,intervals=list(map(len,drift)),mean=sum(values)/len(values),
                p95=values[math.ceil(.95*len(values))-1],peak=values[-1])


def check_support(summary):
    # Fixed flat route, no network smoothing or moving surfaces.
    if summary["peak"]>1.:
        raise ValueError("Loaded ankle moved more than one centimetre per frame")


def summarize(log,require_support=False):
    text = log.read_text(encoding="utf8", errors="replace")
    check_steps(text)
    motion = plant_motion(text)
    check_plant(motion)
    if require_support or "Court support " in text:
        support=support_motion(text)
        print("Authored lateral stance",support)
        if require_support:
            check_support(support)
    phases = {"right": [], "left": [], "back": [], "forward": []}
    history = {}
    for line in re.findall(r"Court plant ([^\r\n]+)",text):
        frame,foot,z,_,_,x,y,*_ = map(float,line.split())
        if foot in history:
            prior,height,u,v = history[foot]
            if frame!=prior+1:
                raise ValueError("Non-consecutive shuttle")
            # Pose evaluation follows the movement command by one frame.
            tick = int(frame)-11
            if max(z,height)<=14:
                phases[list(phases)[(tick%120)//30]].append(math.hypot(x-u,y-v))
        history[foot] = frame,z,x,y
    if motion["samples"]!=620 or min(map(len,phases.values()))<30:
        raise ValueError("Incomplete shuttle or wrong frame rate")
    for phase,values in phases.items():
        print(phase,len(values),round(sum(values)/len(values),3),
              round(sorted(values)[math.ceil(.95*len(values))-1],3))
    return motion


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("logs",nargs="+",type=Path)
    parser.add_argument("--require-support",action="store_true",
                        help="Require both feet to hold within 1 cm per stance interval")
    args=parser.parse_args()
    for log in args.logs:
        print(log.name, "low intervals, mean and p95 in cm per frame")
        data = summarize(log,args.require_support)
        print("all low",data["low"]["after"],"other peak",data["other"]["after"]["max"])
