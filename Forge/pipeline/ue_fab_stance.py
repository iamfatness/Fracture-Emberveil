"""Test small ground-contact corrections in a separate UE lab folder."""
from pathlib import Path
import sys
import unreal as ue

sys.path.insert(0,str(Path(__file__).resolve().parent))
from stance import stance_offsets

def plant():
    if Path(ue.Paths.get_project_file_path()).name!="FabLab.uproject":
        raise RuntimeError("Use a fresh local lab")
    lib=ue.EditorAssetLibrary
    folder="/Game/Stance01"
    if lib.does_directory_exist(folder):
        raise FileExistsError(folder)
    api=ue.AnimPoseExtensions
    rates={"F":(0,1,1.0),"B":(0,-1,1.35),"LL":(1,0,1.35),"RR":(-1,0,1.35)}
    opts=ue.AnimPoseEvaluationOptions()
    for path in lib.list_assets("/Game/InPlace01"):
        if "_Run_Loop_" not in path:
            continue
        clip=ue.load_asset(path)
        dx,dy,rate=rates[clip.get_name().split("_")[-1]]
        n=ue.AnimationLibrary.get_num_keys(clip)
        poses=[api.get_anim_pose_at_frame(clip,i,opts) for i in range(n)]
        def track(bone):
            for p in poses:
                v=api.get_bone_pose(p,bone,ue.AnimPoseSpaces.WORLD).translation
                yield (v.x,v.y,v.z)
        distance=340*clip.get_play_length()/((n-1)*rate)
        offsets=stance_offsets([list(track("foot_"+s)) for s in ("L","R")],(dx*distance,dy*distance))
        hips=[api.get_bone_pose(p,"pelvis",ue.AnimPoseSpaces.LOCAL) for p in poses]
        pos=[h.translation+ue.Vector(x/100,y/100,0) for h,(x,y) in zip(hips,offsets)]
        result=lib.duplicate_asset(path,folder+"/"+clip.get_name())
        if not result.controller.set_bone_track_keys("pelvis",pos,[h.rotation for h in hips],[h.scale3d for h in hips],False):
            raise RuntimeError("Failed to update pelvis")
        if not lib.save_loaded_asset(result,False):
            raise RuntimeError("Failed to save adjusted loop")
plant()
