"""Generate review LODs and pose comparisons in an isolated bpy process."""
import argparse
import hashlib
import json
import math
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def open_source(path):
    bpy.ops.wm.open_mainfile(filepath=str(path), use_scripts=False)
    scene = bpy.context.scene
    rig, = [obj for obj in scene.objects if obj.type == "ARMATURE"]
    meshes = sorted((obj for obj in scene.objects if obj.type == "MESH"), key=lambda obj: obj.name)
    if not meshes or any(obj.find_armature() != rig for obj in meshes):
        raise ValueError("Expected skinned meshes on one armature")
    return scene, rig, meshes


def reduce_mesh(obj, ratio):
    bpy.context.view_layer.objects.active = obj
    modifier = obj.modifiers.new("ReviewReduction", "DECIMATE")
    modifier.ratio = ratio
    modifier.use_collapse_triangulate = True
    obj.modifiers.move(len(obj.modifiers)-1, 0)
    bpy.ops.object.modifier_apply(modifier=modifier.name)


def weights(rig, meshes):
    error = 0
    limit = 0
    for obj in meshes:
        for v in obj.data.vertices:
            influences = [g.weight for g in v.groups if g.weight and
                          obj.vertex_groups[g.group].name in rig.data.bones]
            if not influences or any(not 0 < w <= 1 for w in influences):
                raise ValueError(f"Missing or invalid weights at {obj.name} {v.index}")
            error = max(error, abs(1 - sum(influences)))
            limit = max(limit, len(influences))
    if error > 1e-4 or limit > 4:
        raise ValueError(f"Weight error {error}, max influences {limit}")
    return {"max_weight_error": error, "max_influences": limit,
            "vertices": sum(len(o.data.vertices) for o in meshes),
            "triangles": sum(len(o.data.loop_triangles) for o in meshes)}


def surface(meshes):
    graph = bpy.context.evaluated_depsgraph_get()
    for obj in meshes:
        evaluated = obj.evaluated_get(graph)
        data = evaluated.data
        points = [evaluated.matrix_world @ v.co for v in data.vertices]
        if not all(math.isfinite(n) for p in points for n in p):
            raise ValueError("Non-finite deformation")
        yield points, BVHTree.FromPolygons(points, [t.vertices[:] for t in data.loop_triangles],
                                         all_triangles=True)


def compare(original, reduced):
    delta = []
    for (a, tree_a), (b, tree_b) in zip(original, reduced, strict=True):
        for cloud, tree in [(a, tree_b), (b, tree_a)]:
            delta.extend(tree.find_nearest(p)[3]*1000 for p in cloud)
    delta.sort()
    return {"p95_mm": round(delta[int(.95*len(delta))], 3), "max_mm": round(delta[-1], 3)}


def point(obj, target):
    obj.rotation_euler = (Vector(target)-obj.location).to_track_quat("-Z", "Y").to_euler()


def studio(scene):
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 6
    scene.cycles.use_denoising = True
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 4
    scene.render.resolution_x = scene.render.resolution_y = 640
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.world = bpy.data.worlds.new("Slate")
    scene.world.color = (.055, .078, .12)
    bpy.ops.object.camera_add(location=(1.4, -6, 1.65))
    camera = bpy.context.object
    scene.camera = camera
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 2.55
    point(camera, (0, 0, 1))
    for pos, watts, color in [((-3,-4,4), 450, (1,.83,.68)), ((3,-2,2), 240, (.7,.85,1)),
                              ((0,2,3), 540, (.75,.85,1))]:
        bpy.ops.object.light_add(type="AREA", location=pos)
        light = bpy.context.object
        light.data.energy = watts
        light.data.size = 2
        light.data.color = color
        point(light, (0, 0, 1))


def build(folder, output, render):
    review = json.loads((folder / "review.json").read_text())
    path = folder / "build/Vael.blend"
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != review["files"]["Vael.blend"]:
        raise ValueError("Altered Blender source")
    output.mkdir(parents=True, exist_ok=False)
    results = {"source": digest, "version": bpy.app.version_string, "tiers": []}
    reference = {}
    for index, ratio in enumerate((1, .62, .36)):
        scene, rig, meshes = open_source(path)
        if index:
            for obj in meshes:
                reduce_mesh(obj, ratio)
            bpy.ops.wm.save_as_mainfile(filepath=str(output / f"Vael_LOD{index}.blend"))
            bpy.ops.export_scene.fbx(filepath=str(output / f"Vael_LOD{index}.fbx"),
                                     object_types={"ARMATURE","MESH"}, add_leaf_bones=False,
                                     bake_anim=False, path_mode="COPY", embed_textures=True)
        stats = weights(rig, meshes)
        if index and stats["triangles"] >= results["tiers"][-1]["triangles"]:
            raise ValueError("Expected triangle count reduction")
        results["tiers"].append(stats)
        stats["poses"] = {}
        if render:
            studio(scene)
        for action in sorted(bpy.data.actions, key=lambda a:a.name):
            rig.animation_data.action = action
            scene.frame_set(round(action.frame_range[1]/2))
            current = list(surface(meshes))
            if not index:
                reference[action.name] = current
            else:
                stats["poses"][action.name] = compare(reference[action.name], current)
            if render and (action.name == "Idle" or (not index and action.name in ("Guard", "Sweep", "Run"))):
                scene.render.filepath = str(output / f"LOD{index}-{action.name}.png")
                bpy.ops.render.render(write_still=True)
        print(stats, flush=True)
    (output / "lod.json").write_text(json.dumps(results, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--render", action="store_true")
    args = parser.parse_args()
    build(args.folder.resolve(), args.output.resolve(), args.render)
