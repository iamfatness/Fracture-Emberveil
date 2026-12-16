"""Measure the focus marker in the 720p scripted Sun approach."""
from pathlib import Path
import re
import subprocess

# Four 80 HP quarters separated by three one-pixel dividers.
QUARTERS = re.compile(rb"1{17}01{16}01{16}01{16}")


# A 39 HP loss leaves 59-60 red pixels including the divider columns.
DAMAGED = re.compile(rb"1{17}01{16}01{16}01{7,8}(?!1)")


def focused_strip(rgb, width, height, pattern=QUARTERS):
    if len(rgb)!=width*height*3:
        raise ValueError("Missing focus pixels")
    rows = []
    for y in range(height):
        line = rgb[y*width*3:(y+1)*width*3]
        mask = bytes(49 if r>245 and 115<=g<=127 and 84<=b<=94 else 48
                     for r,g,b in zip(line[::3],line[1::3],line[2::3]))
        for span in pattern.finditer(mask):
            rows.append((span.start()+34,y))
    if len(rows)!=6 or len({x for x,y in rows})!=1 or rows[-1][1]-rows[0][1]!=5:
        raise ValueError("Expected one matching segmented opponent indicator")
    return rows[0]


def check(screens, spaced=False, wide=False):
    # Follow the front opponent from straight ahead into the leftward pass.
    coords = []
    frames = (71,83,97,98,99,100,101,102) if spaced else (71,83,97)
    if wide:
        frames = (71,83,94,95,96,97,98,99,100)
    for frame in frames:
        rgb = subprocess.check_output(["ffmpeg","-v","error","-i",screens/f"MovieFrame{frame:05d}.png",
            "-frames:v","1","-vf","crop=960:220:160:112","-pix_fmt","rgb24","-f","rawvideo","-"])
        x,y = focused_strip(rgb,960,220,DAMAGED if wide and frame>=98 else QUARTERS)
        coords.append((160+x,112+y))
    if wide and (coords[2][0]!=640 or coords[-1][0]>480 or
                 any(b[0]>=a[0] for a,b in zip(coords[3:],coords[4:]))):
        raise ValueError("Expected a continuous left pass through damage")
    if spaced and (abs(coords[2][0]-640)>4 or coords[-1][0]>560):
        raise ValueError("Expected centered approach and later left pass")
    if any(abs(x-640)>4 or y>300 for x,y in coords[:2]) or coords[-1][0]>=620:
        raise ValueError("Focus detached from the front opponent")
    return coords


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("screens",type=Path)
    parser.add_argument("--spaced",action="store_true",help="Check the longer approach through the damage arrow")
    parser.add_argument("--wide",action="store_true",help="Build 93 wide court with a damaged rival")
    args=parser.parse_args()
    print("Focus marker centers and tops",check(args.screens,args.spaced,args.wide))
