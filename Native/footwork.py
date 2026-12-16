"""Compare ground control at fixed simulation rates in the packaged court."""
import argparse
import math
from pathlib import Path
import re
import subprocess
import uuid


def measure(text, hz):
    frames = []
    for line in re.findall(r"Court footwork ([^\r\n]+)",text):
        row = tuple(map(float,line.split()))
        i,dt,side,run,jump,x,y,z,vx,vy,vz,air = row
        # The initial HUD draw can precede the first simulated frame.
        initial = not frames and dt==0 and not any((side,run,jump,vx,vy,vz,air))
        if (not all(map(math.isfinite,row)) or i!=len(frames)+1 or (not initial and abs(dt*hz-1)>.0001)
                or side not in (-1,0,1) or {run,jump,air}-{0,1}):
            raise ValueError("Unexpected input or frame timing")
        frames.append(row)
    if not 3*hz+1<=len(frames)<=3*hz+2:
        raise ValueError("Incomplete footwork trace")
    def first(start, condition):
        for i in range(start,len(frames)):
            if condition(frames[i]):
                return i
        raise ValueError(f"Missing transition after frame {start}")
    right=first(0,lambda r:r[2]==1)
    left=first(right,lambda r:r[2]==-1)
    stop=first(left,lambda r:r[2]==0)
    run=first(stop,lambda r:r[3]==1)
    jump=first(run,lambda r:r[4]==1)
    lift=first(jump,lambda r:r[11]==1)
    land=first(lift,lambda r:r[11]==0)
    start90=first(right,lambda r:r[9]>=306)
    reverse=first(left,lambda r:r[9]<0)
    reverse90=first(reverse,lambda r:r[9]<=-306)
    still=first(stop,lambda r:abs(r[9])<1)
    speed=max(math.hypot(r[8],r[9]) for r in frames)
    if (not right<start90<left<reverse<=reverse90<stop<still<run<jump<lift<land or
            not 339<=speed<=341 or abs(frames[land][7]-frames[jump][7])>3 or
            not 75<max(r[7] for r in frames)-frames[jump][7]<100):
        raise ValueError("Unexpected control, speed or jump")
    return dict(start90Ms=1000*(start90-right)/hz,reverseMs=1000*(reverse-left)/hz,
                reverse90Ms=1000*(reverse90-left)/hz,stopMs=1000*(still-stop)/hz,
                overrunCm=max(r[6] for r in frames[left:reverse+1])-frames[left][6],
                brakingCm=frames[stop][6]-frames[still][6],speed=speed,
                airtimeMs=1000*(land-lift)/hz,apexCm=max(r[7] for r in frames)-frames[jump][7])


def run(game, hz, baseline):
    exe=game/"Fracture/Binaries/Win64/Fracture.exe"
    log=game/"Fracture/Saved"/(uuid.uuid4().hex+".log")
    args=[exe,"-RenderOffScreen","-FractureCapture","-CaptureFootwork","-unattended",
          "-nosound","-nop4","-NoLiveCoding","-NoCrashDialog","-NoSteam","-nosplash",
          "-ResX=640","-ResY=360","-d3d11","-BENCHMARK",f"-FPS={hz}","-abslog="+str(log)]
    if baseline:
        args.append("-BaselineFootwork")
    subprocess.run(args,cwd=exe.parent,check=True,timeout=150,creationflags=subprocess.CREATE_NO_WINDOW)
    print(hz,"baseline" if baseline else "current",log,flush=True)
    result=measure(log.read_text(encoding="utf8",errors="replace"),hz)
    print(result,flush=True)
    return result


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game",type=Path)
    parser.add_argument("--hz",nargs="+",type=int,choices=(30,60,120,144,240),default=[60,144,240])
    args=parser.parse_args()
    for rate in args.hz:
        old,new=(run(args.game.resolve(),rate,b) for b in (True,False))
        if (any(new[k]>=old[k] for k in ("start90Ms","reverse90Ms","overrunCm")) or
                new["brakingCm"]>old["brakingCm"] or abs(new["apexCm"]-old["apexCm"])>1 or
                abs(new["airtimeMs"]-old["airtimeMs"])>1000/rate):
            raise ValueError("Ground response or jump regression")
