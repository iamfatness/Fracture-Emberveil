"""Evaluate retargeted clips locally without exporting source animation."""
from pathlib import Path
import unreal as ue

def evaluate():
    if Path(ue.Paths.get_project_file_path()).name!="FabLab.uproject":
        raise RuntimeError("Expected isolated local project")
    pose_lib=ue.AnimPoseExtensions
    opts=ue.AnimPoseEvaluationOptions()
    paths=[p for p in ue.EditorAssetLibrary.list_assets("/Game/InPlace01") if "/Study_" in p]
    if len(paths)!=8:
        raise ValueError(len(paths))
    for path in paths:
        anim=ue.load_asset(path)
        poses=[pose_lib.get_anim_pose_at_time(anim,anim.get_play_length()*i/60,opts) for i in range(61)]
        def track(name):
            return [pose_lib.get_bone_pose(p,name,ue.AnimPoseSpaces.WORLD).translation for p in poses]
        root=track("Vael")
        pelvis=track("pelvis")
        feet=[[q-v for q,v in zip(track(name),root)] for name in ("foot_L","foot_R")]
        h=[p.z-r.z for p,r in zip(pelvis,root)]
        low=[min(l.z,r.z) for l,r in zip(*feet)]
        motion=[max((p-leg[0]).length() for p in leg) for leg in feet]
        if (not 42<=min(h)<=max(h)<=105 or not 4<=min(low)<=max(low)<=17
                or min(motion)<25 or max(motion)>170 or max(p.length() for p in root)>.1):
            raise RuntimeError("Unexpected scale, root travel or ankle motion in "+path)
        ue.log("FABLAB metrics "+anim.get_name()+" "+str([round(x,2) for x in
            (min(h),max(h),min(low),max(low),*motion,(root[-1]-root[0]).length())]))
evaluate()
