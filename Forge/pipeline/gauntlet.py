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
    options = {}
    if name in ("DawnArc","FanHub","FanLeaf"):
        # The vertex-painted facets have hard seams. Give every triangle
        # independent tangent coordinates and export its flat smoothing group.
        uv = mesh.uv_layers.new(name="FacetUV")
        for poly in mesh.polygons:
            assert len(poly.loop_indices)==3
            for index,coord in zip(poly.loop_indices,((0.,0.),(1.,0.),(0.,1.))):
                uv.data[index].uv = coord
        options["mesh_smooth_type"] = "FACE"
    bpy.ops.export_scene.fbx(filepath=str(target.resolve()), object_types={"MESH"}, bake_anim=False,
                             colors_type="SRGB", use_mesh_modifiers=False, **options)
