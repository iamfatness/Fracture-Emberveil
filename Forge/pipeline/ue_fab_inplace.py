"""Prepare in-place derivatives only in a disposable local FabLab."""
from pathlib import Path
import unreal as ue

def main():
    if Path(ue.Paths.get_project_file_path()).name != "FabLab.uproject":
        raise RuntimeError("Use the isolated FabLab")
    lib,api = ue.EditorAssetLibrary,ue.AnimPoseExtensions
    folder = "/Game/InPlace01"
    if lib.does_directory_exist(folder):
        raise FileExistsError(folder)
    files = [p for p in lib.list_assets("/Game/VaelMotion01") if "/Study_" in p]
    if len(files)!=8:
        raise ValueError(len(files))
    opts=ue.AnimPoseEvaluationOptions()
    for path in files:
        raw=ue.load_asset(path)
        clip=lib.duplicate_asset(path,folder+"/"+raw.get_name())
        count=ue.AnimationLibrary.get_num_keys(raw)
        poses=[api.get_anim_pose_at_frame(raw,i,opts) for i in range(count)]
        world=ue.AnimPoseSpaces.WORLD
        ref=api.get_ref_bone_pose(poses[0],"Vael",world)
        scale=ref.scale3d.z
        ankle=api.get_ref_bone_pose(poses[0],"foot_L",world).translation.z
        if abs(scale-100)>.01 or not 4<ankle<16:
            raise ValueError("Unexpected review skeleton")
        translations,rotations=[],[]
        for p in poses:
            root=api.get_bone_pose(p,"Vael",world)
            hip=api.get_bone_pose(p,"pelvis",world)
            if abs(root.scale3d.z-1)>.01:
                raise ValueError("Unexpected retarget scale")
            floor=min(api.get_bone_pose(p,"foot_"+s,world).translation.z for s in ("L","R"))
            height=hip.translation.z-floor+ankle/scale
            translations.append(ue.Vector(0,0,height))
            rotations.append(hip.rotation)
        ctrl=clip.controller
        ctrl.open_bracket("Restore review units and remove root travel",False)
        try:
            for bone,ts,rs,ss in [("Vael",[ref.translation],[ref.rotation],[ref.scale3d]),
                ("pelvis",translations,rotations,[ue.Vector(1,1,1)]*count)]:
                if not ctrl.set_bone_track_keys(bone,ts,rs,ss,False):
                    raise ValueError(bone)
        finally:
            ctrl.close_bracket(False)
        if not lib.save_loaded_asset(clip,False):
            raise RuntimeError("Failed to save study")
        ue.log("FABLAB in place "+clip.get_name())
main()
