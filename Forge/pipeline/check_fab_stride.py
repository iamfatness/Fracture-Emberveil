"""Estimate ankle drift against Vael's ground speed without exporting animation data."""
from pathlib import Path
import math
import statistics
import unreal as ue


def sample(clip):
    api = ue.AnimPoseExtensions
    opts = ue.AnimPoseEvaluationOptions()
    duration = clip.get_play_length()
    count = round(duration*120)
    dt = duration/count
    poses = [api.get_anim_pose_at_time(clip,i*dt,opts) for i in range(count+1)]
    feet = [[api.get_bone_pose(p,"foot_"+side,ue.AnimPoseSpaces.WORLD).translation
             for p in poses] for side in ("L","R")]
    contacts = [(i/count,(a.x-b.x)/dt,(a.y-b.y)/dt)
                for foot in feet for i,(a,b) in enumerate(zip(foot,foot[1:]))
                if max(a.z,b.z)<=13]
    seam = max((foot[-1]-foot[0]).length() for foot in feet)
    return contacts,seam


def measure():
    if Path(ue.Paths.get_project_file_path()).name != "FabLab.uproject":
        raise RuntimeError("Expected an isolated motion project")
    # Vael faces +Y. A positive X step goes to the character's left.
    axes = {"F":(0,1),"B":(0,-1),"LL":(1,0),"RR":(-1,0)}
    loops, turns = set(),set()
    for path in sorted(ue.EditorAssetLibrary.list_assets("/Game/InPlace01")):
        if "_Run_Loop_" not in path and "_Run_Pivot_" not in path:
            continue
        clip = ue.load_asset(path)
        contacts,seam = sample(clip)
        key = clip.get_name().split("_")[-1]
        if len(contacts)<120 or not all(math.isfinite(v) for r in contacts for v in r):
            raise ValueError("Invalid contact samples")
        if "_Run_Pivot_" in path:
            start = statistics.median(y for t,x,y in contacts if t<.25)
            end = statistics.median(y for t,x,y in contacts if t>.75)
            if start<100 or end> -100:
                raise ValueError("Missing direction reversal")
            ue.log(f"STRIDE pivot {key} early {start:.1f} late {end:.1f} seam {seam:.2f}")
            turns.add(key)
            continue
        dx,dy = axes[key]
        train = [x*dx+y*dy for t,x,y in contacts if t<.5]
        test = [(x,y) for t,x,y in contacts if t>=.5]
        speed = statistics.median(train)
        if speed<=0 or seam>1 or len(test)<50:
            raise ValueError("Wrong heading, seam or sampling")
        rate = max(.45,min(1.8,340/speed))
        def drift(multiplier):
            return statistics.median(math.hypot(x*multiplier-340*dx,y*multiplier-340*dy)
                                     for x,y in test)
        ue.log(f"STRIDE loop {key} speed {speed:.1f} rate {rate:.3f} seam {seam:.2f} "
               f"drift {drift(1):.1f} adjusted {drift(rate):.1f}")
        adjusted = ue.load_asset(path.replace("/InPlace01/","/Stance01/"))
        corrected, join = sample(adjusted)
        if join>1 or len(corrected)!=len(contacts):
            raise ValueError("Contact set or loop seam changed")
        rate = 1. if key=="F" else 1.35
        before = drift(rate)
        test = [(x,y) for t,x,y in corrected if t>=.5]
        after = drift(rate)
        ue.log(f"STRIDE stance {key} {rate:.2f}x before {before:.2f} after {after:.2f}")
        if after>=before:
            raise ValueError("No contact improvement")
        loops.add(key)
    if loops!=set(axes) or turns!={"Lfoot","Rfoot"}:
        raise RuntimeError("Incomplete directional sample set")


measure()
