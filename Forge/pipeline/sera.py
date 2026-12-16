"""Convert the original Sera or Cass review skin with Blender's Python interpreter."""
import sys
from pathlib import Path
import bpy

def export(target):
    cass=target.stem=="Cass"
    if target.exists():
        raise FileExistsError(target)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    source=Path(__file__).resolve().parents[1]/"generated"/("cass.glb" if cass else "sera.glb")
    bpy.ops.import_scene.gltf(filepath=str(source))
    arm,=[o for o in bpy.context.scene.objects if o.type=="ARMATURE"]
    arm.name="Vael"
    count=18 if cass else 19
    assert len(arm.data.bones)==count and (cass or arm.data.bones["shield"].parent.name=="hand_R")
    for obj in list(bpy.context.scene.objects):
        if obj.type!="MESH":
            continue
        if obj.find_armature()!=arm:
            bpy.data.objects.remove(obj,do_unlink=True)
            continue
        if not obj.data.color_attributes or not obj.data.uv_layers:
            raise ValueError("Missing review surface attributes")
    bpy.ops.export_scene.fbx(filepath=str(target),object_types={"ARMATURE","MESH"},
                             add_leaf_bones=False,bake_anim=False)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(target))
    rig,=[o for o in bpy.context.scene.objects if o.type=="ARMATURE"]
    meshes=[o for o in bpy.context.scene.objects if o.type=="MESH"]
    assert len(meshes)==(5 if cass else 4) and len(rig.data.bones)==count and all(
        o.find_armature()==rig and o.data.color_attributes and o.data.uv_layers for o in meshes)
    print(target.stem,"skin verified",sum(len(o.data.vertices) for o in meshes))

if __name__=="__main__":
    export(Path(sys.argv[1]).resolve())
