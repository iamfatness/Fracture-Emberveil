"""Convert the original vertex-painted hand, optionally with articulated fingers."""
import json
from pathlib import Path
import sys

import bpy

source = Path(sys.argv[1])
target = source.with_suffix(".fbx")
if target.exists():
    raise FileExistsError(target)
data = json.loads(source.read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
name = data.get("name","Grip")
mesh = bpy.data.meshes.new(name)
mesh.from_pydata(data["vertices"], [], data["faces"])
mesh.update()
layer = mesh.color_attributes.new(name="Color", type="FLOAT_COLOR", domain="CORNER")
for loop in mesh.loops:
    layer.data[loop.index].color = data["colors"][loop.vertex_index]
obj = bpy.data.objects.new(name, mesh)
bpy.context.scene.collection.objects.link(obj)
if "frames" in data:
    from hand_pose import bake
    bake(obj,data,target)
else:
    bpy.ops.export_scene.fbx(filepath=str(target.resolve()), object_types={"MESH"}, bake_anim=False,
                             colors_type="SRGB", use_mesh_modifiers=False)
