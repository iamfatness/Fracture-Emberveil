"""Compare two offscreen Cass fights with the same scripted inputs."""
import argparse
from pathlib import Path
import re
import subprocess


def matching_events(before,after):
    counts={}
    for pattern in ("fan owner","approach","fan [01]","Cass cast","pulse","sanctuary"):
        left,right=[re.findall(rf"Court {pattern} [^\r\n]+",text) for text in (before,after)]
        if not left or (pattern in ("fan owner","approach") and len(left)!=320):
            raise ValueError(f"Incomplete baseline for {pattern}")
        if left!=right:
            first=next((i for i,(a,b) in enumerate(zip(left,right)) if a!=b),min(len(left),len(right)))
            raise ValueError(f"{pattern} differs at event {first+1} of {len(left)} and {len(right)}")
        counts[pattern]=len(left)
    return counts


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before",type=Path)
    parser.add_argument("after",type=Path)
    parser.add_argument("--movie",type=Path,help="Save a quarter-speed comparison of screen right, baseline on left")
    args=parser.parse_args()
    roots=[game/"Fracture/Saved" for game in (args.before,args.after)]
    logs=[]
    for root in roots:
        matches=[p for p in root.glob("*.log") if re.fullmatch(r"[a-f0-9]{32}",p.stem)]
        if len(matches)!=1:
            parser.error(f"Expected one capture log in {root}")
        logs.append(matches[0].read_text(errors="replace"))
    print("Identical event payloads",matching_events(*logs))
    if not args.movie:
        return
    inputs=[]
    for root in roots:
        folder=root/"Screenshots/Windows"
        if any(not (folder/f"MovieFrame{i:05}.png").is_file() for i in range(78,116)):
            parser.error(f"Missing frames in {folder}")
        inputs.extend(["-framerate","30","-start_number","78","-i",str(folder/"MovieFrame%05d.png")])
    filters="".join(
        f"[{index}:v]crop=460:550:820:154,drawtext=fontfile='C\\:/Windows/Fonts/arialbd.ttf':"
        f"text='{label}':x=20:y=20:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.8[{index}panel];"
        for index,label in enumerate(("BEFORE","AFTER")))
    subprocess.run(["ffmpeg","-loglevel","error","-n",*inputs,"-filter_complex",
                    filters+"[0panel][1panel]hstack,setpts=4*PTS","-t","5","-r","30",
                    "-pix_fmt","yuv420p","-c:v","libx264","-crf","16",str(args.movie)],check=True)


if __name__=="__main__":
    main()
