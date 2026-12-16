"""Compare ground control at fixed simulation rates in the packaged court."""
import argparse
import math
from pathlib import Path
import re
import subprocess
import uuid


def cloth_motion(text,hz):
    """Track cape anchor to lower joint in the fixed-facing Sun chase."""
    rows = [tuple(map(float,s.split())) for s in re.findall(r"Court cloth ([^\r\n]+)",text)]
    if not 5*hz+1<=len(rows)<=5*hz+2:
        raise ValueError("Incomplete cape trace")
    for index,(frame,x,y,z) in enumerate(rows,1):
        if index!=frame or not 36<math.hypot(x,y,z)<45:
            raise ValueError("Detached or missing cape joint")
    def mean(start,end,axis):
        samples = [r[axis] for r in rows if start<=(r[0]-1)/hz<end]
        return sum(samples)/len(samples)
    right,left=mean(.42,.58,2),mean(.84,1.,2)
    apex,fall,settle=mean(1.93,2.07,1),mean(2.32,2.45,1),mean(4.8,5.,1)
    if right>=-3 or left<=3 or fall>=apex-3 or settle<=fall+3:
        raise ValueError(f"Unexpected cape response {right=} {left=} {apex=} {fall=} {settle=}")
    return dict(rightY=right,leftY=left,apexX=apex,fallX=fall,settledX=settle)


def measure(text, hz, chase=False):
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
    seconds=5 if chase else 3
    if not seconds*hz+1<=len(frames)<=seconds*hz+2:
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
    if chase:
        start,back,end=(frames[round(t*hz)][5] for t in (3,3.7,5))
        if start-back<180 or end-back<180 or any(r[11] for r in frames[3*hz:]):
            raise ValueError("Missing grounded retreat or return")
    return dict(start90Ms=1000*(start90-right)/hz,reverseMs=1000*(reverse-left)/hz,
                reverse90Ms=1000*(reverse90-left)/hz,stopMs=1000*(still-stop)/hz,
                overrunCm=max(r[6] for r in frames[left:reverse+1])-frames[left][6],
                brakingCm=frames[stop][6]-frames[still][6],speed=speed,
                airtimeMs=1000*(land-lift)/hz,apexCm=max(r[7] for r in frames)-frames[jump][7])


def contact(text,hz,ally,spacing):
    rows = re.findall(r"Court blocker ([01]) ([\d.-]+) ([\d.-]+)",text)
    if len(rows)!=1 or int(rows[0][0])!=ally:
        raise ValueError("Missing or wrong blocker")
    x,y = map(float,rows[0][1:])
    frames = [tuple(map(float,r.split())) for r in re.findall(r"Court footwork ([^\r\n]+)",text)]
    if not 3*hz+1<=len(frames)<=3*hz+2 or any(
            len(row)!=12 or not all(map(math.isfinite,row)) or row[0]!=i+1 or
            (i and abs(row[1]*hz-1)>.0001) or row[4] or row[11]
            for i,row in enumerate(frames)):
        raise ValueError("Invalid ground contact trace")
    if abs(frames[0][5]+290-x)>1 or abs(frames[0][6]-y)>1:
        raise ValueError("Blocker must start 290 cm directly ahead")
    distance = min(math.hypot(r[5]-x,r[6]-y) for r in frames)
    first = next((i for i,r in enumerate(frames) if r[2]==1),-1)
    end = next((i for i,r in enumerate(frames) if r[2]==1 and not r[3]),-1)
    if not hz<first<end<2*hz or not all(r[3] for r in frames[first:end]):
        raise ValueError("Missing diagonal contact input")
    # The 206 cm approach from rest is still ending at 1.0 s at 144 Hz.
    # Measure the final 200 ms of the held forward input before strafing.
    stop = [x-r[5] for r in frames[first-math.ceil(.2*hz):first]]
    side = frames[end][6]-frames[first][6]
    retreat = frames[2*hz][5]-frames[-1][5]
    expected = (108 if ally else 135) if spacing else 84
    if (not stop or max(stop)-min(stop)>1 or abs(distance-expected)>1 or
            abs(stop[-1]-expected)>1 or side<44 or retreat<180):
        raise ValueError(f"Blocker regression {distance=} {stop=} {side=} {retreat=}")
    arrived = next(i for i in range(first) if abs(x-frames[i][5]-expected)<=1)
    return dict(closestCm=distance,atSeconds=arrived/hz,slideCm=side,retreatCm=retreat)


def run(game, hz, baseline, blocker=None, spacing=False, movie=None, chase=False):
    exe=game/"Fracture/Binaries/Win64/Fracture.exe"
    log=game/"Fracture/Saved"/(uuid.uuid4().hex+".log")
    args=[exe,"-RenderOffScreen","-FractureCapture","-CaptureFootwork","-unattended",
          "-nosound","-nop4","-NoLiveCoding","-NoCrashDialog","-NoSteam","-nosplash",
          "-ResX=640","-ResY=360","-d3d11","-BENCHMARK",f"-FPS={hz}","-abslog="+str(log)]
    seconds=5 if chase else 3
    if chase:
        args.extend(["-FootworkChase","-SolidAllies"])
    if movie:
        screens=game/"Fracture/Saved/Screenshots/Windows"
        if movie.exists() or any(screens.glob("MovieFrame*.png")):
            raise FileExistsError("Use a fresh extraction and unused movie path")
        args.remove("-ResX=640")
        args.remove("-ResY=360")
        args.extend(["-DUMPMOVIE","-ResX=1280","-ResY=720","-NoScreenMessages"])
    if blocker:
        args.append("-CaptureContact")
        if blocker=="ally":
            args.append("-ContactAlly")
        if not spacing:
            args.append("-CourtCapsuleOnly")
    elif baseline:
        args.append("-BaselineFootwork")
    subprocess.run(args,cwd=exe.parent,check=True,timeout=150,creationflags=subprocess.CREATE_NO_WINDOW)
    if blocker:
        result = contact(log.read_text(encoding="utf8",errors="replace"),hz,blocker=="ally",spacing)
        print(hz,blocker,"default" if spacing else "capsule control",result,log,flush=True)
        return result
    print(hz,"baseline" if baseline else "current",log,flush=True)
    text=log.read_text(encoding="utf8",errors="replace")
    result=measure(text,hz,chase)
    if chase and "Court cloth " in text:
        result["capeCm"]=cloth_motion(text,hz)
    if movie:
        if len(list(screens.glob("MovieFrame*.png")))<seconds*hz:
            raise ValueError("Missing footwork frames")
        subprocess.run(["ffmpeg","-loglevel","error","-xerror","-n","-framerate",str(hz),
                        "-i",screens/"MovieFrame%05d.png","-pix_fmt","yuv420p","-crf","16",
                        "-frames:v",str(seconds*hz),movie],check=True,timeout=120)
    print(result,flush=True)
    return result


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game",type=Path)
    parser.add_argument("--hz",nargs="+",type=int,choices=(30,60,120,144,240),default=[60,144,240])
    parser.add_argument("--contact", choices=("rival","ally"))
    parser.add_argument("--movie",type=Path,help="Film current movement at a single fixed rate")
    parser.add_argument("--chase",action="store_true",help="Film third-person retreat and return")
    args=parser.parse_args()
    if args.chase and (not args.movie or args.hz[0]>144):
        parser.error("Use --chase with --movie and a fixed rate up to 144 Hz")
    if args.movie and (args.contact or len(args.hz)!=1):
        parser.error("Use --movie with a single --hz and no --contact")
    for rate in args.hz:
        if args.contact:
            for spaced in (False,True):
                run(args.game.resolve(),rate,False,args.contact,spaced)
            continue
        if args.movie:
            run(args.game.resolve(),rate,False,movie=args.movie,chase=args.chase)
            continue
        old,new=(run(args.game.resolve(),rate,b) for b in (True,False))
        if (any(new[k]>=old[k] for k in ("start90Ms","reverse90Ms","overrunCm")) or
                new["brakingCm"]>old["brakingCm"] or abs(new["apexCm"]-old["apexCm"])>1 or
                abs(new["airtimeMs"]-old["airtimeMs"])>1000/rate):
            raise ValueError("Ground response or jump regression")
