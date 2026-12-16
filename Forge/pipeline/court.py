"""Bake the static 5v5 review court in an isolated background Blender process."""
import hashlib
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(meshes, report):
    bounds = [obj.matrix_world @ Vector(point) for obj in meshes for point in obj.bound_box]
    low = [min(v[i] for v in bounds) for i in range(3)]
    high = [max(v[i] for v in bounds) for i in range(3)]
    a, b = report["bounds"]
    expected = [a[0], -b[2], a[1], b[0], -a[2], b[1]]
    if max(abs(u-v) for u, v in zip(low+high, expected)) > .0001:
        raise RuntimeError(f"Bounds drifted {low}, {high}")
    triangles = sum(len(f.vertices)-2 for obj in meshes for f in obj.data.polygons)
    if triangles != report["triangles"]:
        raise RuntimeError(f"Triangle count changed to {triangles}")
    mats = {slot.material for obj in meshes for slot in obj.material_slots if slot.material}
    images = {n.image for m in mats if m.use_nodes for n in m.node_tree.nodes
              if n.type == 'TEX_IMAGE' and n.image}
    if len(mats) != report["materials"] or len(images) != 4 or any(tuple(i.size) != (512,512) for i in images):
        raise RuntimeError(f"Material or image loss ({len(mats)} materials, {len(images)} images)")
    texture_hashes = {m.name: hashlib.sha256(n.image.packed_file.data).hexdigest()
                      for m in mats if m.use_nodes for n in m.node_tree.nodes
                      if n.type == 'TEX_IMAGE' and n.image and n.image.packed_file}
    if len(set(texture_hashes.values())) != 4:
        raise RuntimeError("Missing or duplicate embedded texture")
    return dict(assignments=texture_hashes, minimum=low, maximum=high, triangles=triangles, materials=len(mats), textures=len(images))


def run(folder):
    source = folder / "Basalt.glb"
    report = json.loads((folder / "Basalt.json").read_text())
    if report["sha256"] != sha(source) or report["status"] != "internal-review":
        raise RuntimeError("Unverified asset")
    for name in ("scene.js", "world.js", "court.js", "court.webp"):
        if sha(Path(__file__).resolve().parents[2] / "Web" / name) != report["hashes"][name]:
            raise RuntimeError("Web source changed since export")
    destination = folder / "DCC"
    destination.mkdir()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    original = check(meshes, report)
    bpy.ops.object.select_all(action='DESELECT')
    for obj in meshes:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.join()
    model = bpy.context.object
    model.name = "BasaltCourt"
    model.data.name = model.name
    # Keep the pivot on the gameplay origin for additive placement.
    bpy.context.scene.cursor.location = (0,0,0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    # glTF embedded images start with empty file paths. The FBX exporter uses
    # paths as media IDs and would collapse all four textures to one entry.
    for image in bpy.data.images:
        if image.packed_file:
            image.filepath_raw = "//" + image.name + ".png"
    bpy.ops.file.pack_all()
    blend, fbx = [destination / name for name in ("Basalt.blend","Basalt.fbx")]
    bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    bpy.ops.export_scene.fbx(filepath=str(fbx), object_types={'MESH'}, bake_anim=False,
                             path_mode='COPY', embed_textures=True, use_mesh_modifiers=False)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(fbx), use_image_search=False)
    model, = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    if model.location.length > .0001:
        raise RuntimeError("Pivot moved on reimport")
    final = check([model], report)
    if original["assignments"] != final["assignments"]:
        raise RuntimeError("Texture assignments changed")
    audit = dict(source=report["sha256"], blender=bpy.app.version_string, glb=original, fbx=final,
                 files={p.name: sha(p) for p in [blend,fbx]})
    (destination/"audit.json").write_text(json.dumps(audit, indent=2))
    print(audit)


if __name__ == "__main__":
    if not bpy.app.background:
        raise RuntimeError("Use a new background process")
    run(Path(sys.argv[-1]).resolve())
