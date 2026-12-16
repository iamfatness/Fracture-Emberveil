"""Compare motion by direction in the fixed 240 cm/s packaged shuttle."""
import argparse
import math
from pathlib import Path
import re
from capture import plant_motion, check_steps, check_plant


def summarize(log):
    text = log.read_text(encoding="utf8", errors="replace")
    check_steps(text)
    motion = plant_motion(text)
    check_plant(motion)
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
    for log in parser.parse_args().logs:
        print(log.name, "low intervals, mean and p95 in cm per frame")
        data = summarize(log)
        print("all low",data["low"]["after"],"other peak",data["other"]["after"]["max"])
