"""Compare identical close ally, distant ally and close rival views offscreen."""
from pathlib import Path
import argparse
import subprocess

from capture import capture


def center(image, height):
    side = height//6
    return subprocess.check_output([
        "ffmpeg","-v","error","-i",image,"-vf",f"crop={side}:{side}",
        "-frames:v","1","-f","rawvideo","-pix_fmt","rgb24","-"])


def difference(before, after):
    if not before or len(before)!=len(after) or len(before)%3:
        raise ValueError("Invalid RGB comparison")
    changed = sum(any(abs(x-y)>24 for x,y in zip(before[i:i+3],after[i:i+3]))
                  for i in range(0,len(before),3))
    return changed*3/len(before)


def compare(game, height, moon):
    views = [capture(game,True,height=height,moon=moon,sightline=mode)
             for mode in ("solid","mask")]
    near,far,rival = [difference(center(a,height),center(b,height)) for a,b in zip(*views)]
    print("Center changed fraction",dict(near=near,far=far,rival=rival))
    if near<.5 or max(far,rival)>.05:
        raise ValueError("Expected the close ally alone to clear the reticle")


def gear_compare(game,height,moon):
    solid,masked,hidden = [capture(game,True,height=height,moon=moon,sightline=mode)
                           for mode in ("gear-solid","gear","gear-hidden")]
    pairs = []
    for sources in zip(solid,masked,hidden):
        a,b,c = [center(image,height) for image in sources]
        pairs.append((difference(a,b),difference(b,c),difference(a,c)))
    print("Arc changed fractions solid-mask, mask-hidden, solid-hidden",pairs)
    near,far,rival = pairs
    if near[0]<.4 or near[1]>=near[2]*.45 or max(far[0],rival[0])>.05 or min(far[2],rival[2])<.05:
        raise ValueError("Expected a clear nearby friendly dial and unchanged far and rival dials")


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game",type=Path)
    parser.add_argument("--height",type=int,choices=(720,1080),default=720)
    parser.add_argument("--moon",action="store_true")
    parser.add_argument("--require-plant",action="store_true",help="Require paired foot travel traces on build 64+")
    parser.add_argument("--steps",action="store_true",help="Measure the directional step fixture")
    parser.add_argument("--movie",type=Path,help="Record the step fixture in a fresh extraction")
    parser.add_argument("--lineup",action="store_true",help="Compare Vael and Sera at equal distance from three angles")
    parser.add_argument("--gear",action="store_true",help="Compare near, far and rival carried equipment")
    parser.add_argument("--signals",action="store_true",help="Check cast ring cues on the free hand")
    parser.add_argument("--diagonal",action="store_true",help="Use a diagonal out-and-back in the last shuttle")
    args = parser.parse_args()
    if args.diagonal and not args.steps:
        parser.error("--diagonal requires --steps")
    if args.require_plant and not args.steps:
        parser.error("--require-plant requires --steps")
    if args.movie and not args.steps:
        parser.error("--movie requires --steps")
    if sum((args.steps,args.signals,args.gear,args.lineup))>1:
        parser.error("Choose one fixture")
    if args.steps:
        capture(args.game.resolve(),True,height=args.height,moon=args.moon,sightline="diagonal" if args.diagonal else "steps",movie=args.movie,
                require_plant=args.require_plant)
    elif args.lineup:
        capture(args.game.resolve(),True,height=args.height,moon=args.moon,sightline="lineup")
    elif args.gear:
        gear_compare(args.game.resolve(),args.height,args.moon)
    elif args.signals:
        capture(args.game.resolve(),True,height=args.height,moon=args.moon,sightline="signals")
    else:
        compare(args.game.resolve(),args.height,args.moon)
