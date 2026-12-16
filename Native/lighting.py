"""Compare matched Sun and Moon fight views in one extracted Windows build."""
import argparse
from pathlib import Path
import subprocess

from capture import capture


def tones(rgb):
    if not rgb or len(rgb)%3:
        raise ValueError("Expected nonempty RGB pixels")
    luma = [(54*r+183*g+19*b)//256 for r,g,b in zip(rgb[::3],rgb[1::3],rgb[2::3])]
    return dict(mean=round(sum(luma)/len(luma),2),
                whitePct=round(100*sum(y>=248 for y in luma)/len(luma),3),
                blackPct=round(100*sum(y<=8 for y in luma)/len(luma),3))


def compare(game, output, moon):
    if output.exists():
        raise FileExistsError(output)
    pairs = [capture(game,True,moon=moon,measure=True,fight=True,flat_light=mode)
             for mode in (True,False)]
    args = []
    for i,(before,after) in enumerate(zip(*pairs)):
        for view in (before,after):
            args.extend(["-i",view])
            # Exclude the score panel and the bottom ability/health strips.
            raw = subprocess.check_output(["ffmpeg","-v","error","-i",view,
                "-vf","crop=1280:500:0:116","-frames:v","1","-pix_fmt","rgb24","-f","rawvideo","-"])
            if len(raw)!=1280*500*3:
                raise ValueError("Incomplete lighting capture")
            report = tones(raw)
            if i==1:
                # Fixed frame 150. The same rival's face is centered at (484,312)
                # from either spawn. Exclude hair, pauldrons and the eclipse.
                face = b"".join(raw[3*(1280*y+462):3*(1280*y+504)] for y in range(294-116,332-116))
                report["faceMean"] = tones(face)["mean"]
            print(("control" if view==before else "eclipse"),i,report)
    subprocess.run(["ffmpeg","-v","error","-n",*args,"-filter_complex",
                    "xstack=inputs=6:layout=0_0|1280_0|0_720|1280_720|0_1440|1280_1440,scale=1440:1215",
                    "-frames:v","1",output],check=True)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--moon",action="store_true")
    args = parser.parse_args()
    compare(args.game.resolve(),args.output,args.moon)
